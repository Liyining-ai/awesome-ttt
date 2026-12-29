import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

from build import generate, latest_readings, replace_readings
from catalog import load_catalog, research_index, safe_url, title_key
from discover import (HISTORY_KEY, STATUS, fetch, merge_blogs, merge_candidates, merge_dois, openalex_papers,
                      parse_blog, parse_feed, record_run, scan, score_paper)

ATOM = (Path(__file__).parent / 'fixtures/arxiv.xml').read_bytes()
BLOG = 'https://research.example/feed.xml'
EMPTY_DOIS = b'{"meta":{"count":0},"results":[]}'
RSS = b"""<rss><channel>
<item><title>Notes on fast weights &amp; memory</title>
<link>https://research.example/post/#part</link>
<pubDate>Tue, 27 Oct 2026 10:30:00 GMT</pubDate></item>
<item><title>More inference compute</title>
<link>https://research.example/unrelated</link>
<pubDate>Tue, 27 Oct 2026 10:30:00 GMT</pubDate></item>
</channel></rss>"""


class DiscoveryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        for name in ['papers', 'blogs', 'candidates', 'doi_candidates', 'blog_candidates']:
            self.write(name, [])
        self.write('sources', {'Research': BLOG})
        self.write('last_scan', {})

    def write(self, name, value):
        (self.path / (name + '.json')).write_text(json.dumps(value), encoding='utf-8')

    def read(self, name):
        return load_catalog(self.path / (name + '.json'))

    def run_scan(self, arxiv=ATOM, blog=RSS, today='2026-11-01', dry_run=False, doi=EMPTY_DOIS):
        with patch('discover.download', side_effect=[arxiv, doi, blog]), \
                redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            return scan(today, '2026-10-01', 100, data=self.path, dry_run=dry_run)

    def test_rss_matching_dates_and_url(self):
        posts = parse_blog(RSS, 'Research', BLOG)
        self.assertEqual([{'title': 'Notes on fast weights & memory', 'url': 'https://research.example/post/',
                           'date': '2026-10-27', 'source': 'Research', 'status': STATUS}], posts)

    def test_atom_alternate_link_and_summary(self):
        xml = """<feed xmlns="http://www.w3.org/2005/Atom">
          <entry><title>Learning from context</title><summary>Test‑time training in practice.</summary>
          <link rel="self" href="/metadata"/><link href="/article" rel="alternate"/>
          <published>2026-10-25T23:30:00-08:00</published><updated>2026-10-27</updated></entry>
          </feed>"""
        post, = parse_blog(xml, 'Blog', BLOG)
        self.assertEqual('https://research.example/article', post['url'])
        self.assertEqual('2026-10-25', post['date'])

    def test_invalid_feeds_and_urls(self):
        for url in ['http://bad.test', 'javascript:alert(1)', 'https://user@host/', 'https://[', 'https://x\\@y/']:
            self.assertFalse(safe_url(url))
        with self.assertRaises(ValueError):
            parse_blog(RSS.replace(b'research.example', b'other.example'), 'Research', BLOG)
        with self.assertRaises(ValueError):
            parse_feed('<feed/>')

    def test_blog_deduplication_and_dates(self):
        post, = parse_blog(RSS, 'Blog', BLOG)
        other = dict(post, url='https://research.example/translation/')
        for current, curated, cutoff, today, count in [
                ([], [], '2026-10-27', '2026-10-30', 1),
                ([], [], '2026-10-29', '2026-10-30', 0),
                ([], [], '2026-10-01', '2026-10-26', 0),
                ([post], [], '2026-10-29', '2026-10-30', 1),
                ([post], [dict(other, status=None)], '2026-10-01', '2026-10-30', 0)]:
            self.assertEqual(count, len(merge_blogs(current, [post, other], curated, cutoff, today)))

    def test_idempotent_and_no_promotion(self):
        self.assertEqual([], self.run_scan())
        before = self.snapshot()
        self.run_scan()
        self.assertEqual(before, self.snapshot())
        self.assertEqual(1, len(self.read('candidates')))
        self.assertEqual(1, len(self.read('blog_candidates')))
        self.assertEqual([], self.read('papers'))
        self.assertEqual([], self.read('blogs'))
        self.assertTrue(all(not row['curated'] for row in research_index([], self.path)['items']))

    def test_curated_overrides_candidate(self):
        self.run_scan()
        self.write('blogs', [dict(self.read('blog_candidates')[0], summary='A review.')])
        paper = dict(load_catalog()[0], arxiv='2610.99999')
        rows = research_index([paper], self.path)['items']
        self.assertEqual(2, len(rows))
        self.assertTrue(all(row['curated'] for row in rows))

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.path.iterdir()}

    def test_partial_failure_keeps_prior_dates_and_posts(self):
        self.run_scan()
        posts = self.read('blog_candidates')
        self.assertEqual(['Research'], self.run_scan(blog=b'<html>', today='2026-11-02'))
        self.assertEqual(posts, self.read('blog_candidates'))
        self.assertEqual({'arXiv': '2026-11-02', 'OpenAlex': '2026-11-02', 'Research': '2026-11-01'}, self.read('last_scan'))
        self.assertEqual(['arXiv'], self.run_scan(arxiv=TimeoutError(), today='2026-11-03'))
        self.assertEqual(1, len(self.read('candidates')))
        self.assertEqual({'arXiv': '2026-11-02', 'OpenAlex': '2026-11-03', 'Research': '2026-11-03'}, self.read('last_scan'))

    def test_total_failure_and_dry_run_never_write(self):
        before = self.snapshot()
        self.run_scan(dry_run=True)
        self.assertEqual(before, self.snapshot())
        with self.assertRaises(RuntimeError):
            self.run_scan(arxiv=TimeoutError(), blog=OSError(), doi=TimeoutError())
        self.assertEqual(before, self.snapshot())

    def test_scope_requires_evidence(self):
        for title, abstract in [
            ('TTT-Drive', 'Learn a TTT fast-weight memory from multiple views.'),
            ('Mutable inference', 'Inference-time learning adds backward passes and weight updates.'),
            ('Vision test-time adaptation', 'We update a sparse set of parameters at inference.'),
            ('Adapting a detector', 'We propose an adapter for test-time training.'),
        ]:
            with self.subTest(title=title):
                self.assertGreaterEqual(score_paper(dict(title=title, abstract=abstract))[0], 4)
        for title, abstract in [
            ('Fast-weight optimization', 'An optimizer for offline language model pretraining.'),
            ('Test-time adaptation', 'Our method requires no parameter updates.'),
            ('Test-time learning in agents', 'Store lessons in a text file.'),
            ('Generalizing across domains', 'Our method works by bypassing test-time fine-tuning or gradient updates.'),
            ('Training-free adaptation', 'A baseline uses test-time training with fast weights.'),
            ('Corrections to TTT', 'A tensor calculation.'),
        ]:
            with self.subTest(title=title):
                self.assertLess(score_paper(dict(title=title, abstract=abstract))[0], 4)

    def test_arxiv_paging_dates_and_zero(self):
        page = ATOM.replace(b'</feed>', b'<totalResults>4</totalResults></feed>')
        with patch('discover.time.sleep') as delay, patch('discover.download', return_value=page) as download:
            self.assertEqual(4, len(fetch(2, '2026-10-30', '2026-11-01')))
            url = download.call_args_list[-1].args[0]
            self.assertIn('start=2', url)
            self.assertIn('202610300000+TO+202611012359', url)
            delay.assert_called_once_with(3.2)
        with patch('discover.download', return_value=b'<feed><totalResults>0</totalResults></feed>'):
            self.assertEqual([], fetch(20, '2026-10-30', '2026-11-01'))

    def test_monthly_history_recovers_older_titles_and_retries_failures(self):
        old = ATOM.replace(b'2610.99999', b'2512.01643').replace(b'2026-10-30', b'2025-12-01')
        old = old.replace(b'Test-Time Training with Fast Weights for Memory',
                          b'ViT$^3$: Unlocking Test-Time Training in Vision')
        env = dict(GITHUB_EVENT_NAME='schedule', GITHUB_RUN_ID='15',
                   GITHUB_STEP_SUMMARY=str(self.path / 'summary.txt'))
        self.write('last_scan', {HISTORY_KEY: '2026-10-31'})
        with patch.dict(os.environ, env), patch('discover.time.sleep'), patch('discover.record_run') as log, \
                redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            def run(history):
                with patch('discover.download', side_effect=[ATOM, EMPTY_DOIS, RSS, history]) as req:
                    failed = scan('2026-11-01', '2026-10-01', 200, report=True, data=self.path)
                return failed, req
            failed, _ = run(TimeoutError())
            self.assertEqual([HISTORY_KEY], failed)
            self.assertEqual('2026-10-31', self.read('last_scan')[HISTORY_KEY])
            self.assertEqual(1, len(self.read('candidates')))
            failed, req = run(old)
            self.assertEqual([], failed)
            self.assertIn('201901010000+TO+202609302359', req.call_args.args[0])
            self.assertNotIn('abs%3A', req.call_args.args[0])
            self.assertEqual((1, 0, 1, 'checked'), log.call_args.args[-4:])
            self.assertEqual('2026-11-01', self.read('last_scan')[HISTORY_KEY])
            self.assertEqual(['2610.99999', '2512.01643'], [p['arxiv'] for p in self.read('candidates')])
            self.assertEqual(3, run(old)[1].call_count)
            self.assertEqual((0, 0, 0, ''), log.call_args.args[-4:])
            self.assertEqual(2, len(self.read('candidates')))
            self.assertEqual([], self.read('papers'))

    def test_curated_vision_papers_survive_the_window_and_have_no_duplicates(self):
        index = research_index(load_catalog())['items']
        for aid, name in [('2512.01643', 'ViT³'), ('2605.02772', 'T⁵')]:
            paper, = [p for p in index if p.get('arxiv') == aid]
            self.assertTrue(paper['curated'] and paper['featured'])
            self.assertIn('vision', paper['tags'])
            self.assertIn('github.com/LeapLabTHU/', paper['code'])
            self.assertIn(name, paper.get('model', paper['title']))
            candidate = dict(title=paper['title'], abstract='', published=paper['date'], arxiv=aid)
            self.assertGreaterEqual(score_paper(candidate)[0], 4)
            self.assertEqual(([], 0), merge_candidates([], [candidate], set(), '2026-10-31', '2026-12-29'))
        for spelling in ('ViT$^3$', 'ViT^3', 'ViT³', r'$\text{ViT}^{3}$'):
            self.assertEqual('vit3', title_key(spelling))
        self.assertNotEqual(title_key('ET$^5$'), title_key('T⁵'))

    def test_explicit_titles_survive_a_full_broad_queue(self):
        old = dict(title='Test-Time Training in Vision', published='2025-12-01', arxiv='2512.01643')
        busy = [dict(title=f'Online learning {i}', published='2026-12-01', arxiv=f'2612.{i:05d}')
                for i in range(301)]
        queue, _ = merge_candidates(busy + [old], [], set(), '2026-12-01', '2026-12-29')
        self.assertEqual(301, len(queue))
        self.assertEqual(old, queue[-1])

    def test_openalex_scope_and_precedence(self):
        article = dict(title='Test-time training in 3D', doi='https://doi.org/10.1234/example',
                       publication_date='2026-10-15', type='article')
        body = json.dumps({'results': [
            article, dict(article, type='dataset'), dict(article, title='Fast weight gain'),
            dict(article, doi='https://doi.org/10.48550/arXiv.2610.12345'), dict(article, doi='javascript:bad')
        ]}).encode()
        item, = openalex_papers(body)
        self.assertEqual([], merge_dois([], [item], [], [{'title': 'Test Time Training in 3D'}],
                                        '2026-10-01', '2026-11-01'))
        self.run_scan(doi=body)
        rows = research_index([], self.path)['items']
        self.assertEqual(1, len([r for r in rows if r['url'] == article['doi'] and not r['curated']]))
        self.assertEqual(['OpenAlex'], self.run_scan(doi=b'{}'))
        self.assertEqual([item], self.read('doi_candidates'))
        with self.assertRaises(ValueError):
            openalex_papers(b'{"meta":{"count":101},"results":[]}')

    def test_history_preserves_zero_and_replaces_retries(self):
        log = self.path / 'DISCOVERY.md'
        log.write_text('# Runs\n\n<!-- RUNS -->\n', encoding='utf-8')
        for run in range(1, 33):
            record_run(log, str(run), 'schedule', '2026-11-02', 3, 3, 2, 1)
        record_run(log, '32', 'schedule', '2026-11-02', 3, 3, 0, 0)
        text = log.read_text(encoding='utf-8')
        self.assertEqual(30, text.count('Scheduled'))
        self.assertEqual(1, text.count('runs/32)'))
        self.assertIn('3/3 | 0 | 0 |', text)
        self.assertNotIn('runs/2)', text)
        record_run(log, '33', 'schedule', '2026-12-01', 3, 3, 7, 0, 6, 'checked')
        self.assertIn('3/3 (history checked) | 7 (6 historical) | 0 |', log.read_text(encoding='utf-8'))

    def test_markdown_has_safe_links_and_both_kinds(self):
        rows = [dict(kind='paper', title='Title | [x](bad)\n<img>', date='2026-11-01',
                     url='https://doi.org/10.1234/(abc)', curated=False)] * 4
        rows.append(dict(rows[0], kind='blog', title='Older post', date='2026-01-01', curated=True))
        for zh in (False, True):
            text = latest_readings(rows, zh)
            self.assertEqual(3, text.count('[Title'))
            self.assertIn('Older post', text)
            self.assertIn('Title \\|', text)
            self.assertIn('%28abc%29', text)
            self.assertNotIn('<img>', text)
            self.assertNotIn('[x](bad)', text)
            with self.assertRaises(ValueError):
                replace_readings('missing markers', text)

    def test_feeds_and_site_match_the_index(self):
        papers = load_catalog()
        generated = {path.name: body for path, body in generate(papers).items()}
        items = research_index(papers)['items']
        self.assertEqual(len(items), len({item['url'] for item in items}))
        combined = ET.fromstring(generated['latest.xml']).findall('channel/item')
        self.assertEqual([item['url'] for item in items[:100]], [item.findtext('link') for item in combined])
        curated = ET.fromstring(generated['feed.xml']).findall('channel/item')
        self.assertTrue(all(item.findtext('category') == 'paper' for item in curated))
        self.assertTrue(all('Unreviewed' not in item.findtext('title') for item in curated))
        self.assertEqual(items, json.loads(generated['catalog.js'].split(' = ', 1)[1].rstrip(';\n'))['items'])


if __name__ == '__main__':
    unittest.main()
