import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

from build import generate
from catalog import load_catalog, research_index, safe_url
from discover import STATUS, merge_blogs, parse_blog, parse_feed, scan

ATOM = (Path(__file__).parent / 'fixtures/arxiv.xml').read_bytes()
BLOG = 'https://research.example/feed.xml'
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
        for name in ['papers', 'blogs', 'candidates', 'blog_candidates']:
            self.write(name, [])
        self.write('sources', {'Research': BLOG})
        self.write('last_scan', {})

    def write(self, name, value):
        (self.path / (name + '.json')).write_text(json.dumps(value), encoding='utf-8')

    def read(self, name):
        return load_catalog(self.path / (name + '.json'))

    def run_scan(self, arxiv=ATOM, blog=RSS, today='2026-11-01', dry_run=False):
        with patch('discover.download', side_effect=[arxiv, blog]), \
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
        self.assertEqual({'arXiv': '2026-11-02', 'Research': '2026-11-01'}, self.read('last_scan'))
        self.assertEqual(['arXiv'], self.run_scan(arxiv=TimeoutError(), today='2026-11-03'))
        self.assertEqual(1, len(self.read('candidates')))
        self.assertEqual({'arXiv': '2026-11-02', 'Research': '2026-11-03'}, self.read('last_scan'))

    def test_total_failure_and_dry_run_never_write(self):
        before = self.snapshot()
        self.run_scan(dry_run=True)
        self.assertEqual(before, self.snapshot())
        with self.assertRaises(RuntimeError):
            self.run_scan(arxiv=TimeoutError(), blog=OSError())
        self.assertEqual(before, self.snapshot())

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
