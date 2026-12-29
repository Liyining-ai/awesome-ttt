#!/usr/bin/env python3
"""Daily arXiv, OpenAlex and blog discovery. Curated catalogs are read-only."""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode, urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

from catalog import ROOT, load_catalog, safe_url, title_key, research_index

DATA = ROOT / 'data'
API = 'https://export.arxiv.org/api/query'
TERMS = {
    'ti': ('test-time training', 'test time training', 'TTT', 'fast weights', 'fast weight',
           'test-time adaptation', 'test-time fine-tuning', 'test-time finetuning',
           'test-time learning', 'test-time memorization', 'inference-time learning',
           'inference-time training', 'test-time reinforcement learning', 'test-time self-distillation'),
    'abs': ('test-time training', 'test time training', 'TTT layer', 'TTT layers',
            'fast weight', 'fast weights', 'inference-time training', 'inference-time learning',
            'test-time fine-tuning', 'test-time finetuning', 'test-time memorization',
            'test-time trainable', 'test-time learning'),
}
QUERY = ' OR '.join(f'{field}:"{term}"' for field, terms in TERMS.items() for term in terms)
HISTORY_START = '2019-01-01'
HISTORY_QUERY = 'ti:"test-time training" OR ti:"test time training" OR ti:"TTT layers"'
HISTORY_TITLE = re.compile(r'\b(?:test time training|ttt layers?)\b')
HISTORY_KEY = 'arXiv history'
NS = {'a': 'http://www.w3.org/2005/Atom'}
ID_PATTERN = re.compile(r'/abs/(\d{4}\.\d{4,5})(?:v\d+)?$')
KEYWORDS = {
    'test time training': 7, 'test time trainable': 5, 'ttt layer': 5, 'fast weight': 4,
    'nonlinear memory': 2, 'recurrent memory': 2, 'long context': 1,
}
BLOG_PATTERN = re.compile(
    r'\b(?:test time (?:training|learning|memorization)|ttt (?:layers?|e2e|mlp|linear)|'
    r'inference time (?:training|learning)|test time (?:fine tuning|finetuning)|'
    r'(?:in place|end to end) ttt|fast weights?|deltattt|parattt|uttt)\b|测试时训练|测试时学习'
)
STATUS = 'UNVERIFIED — requires human review'
LOCAL = timezone(timedelta(hours=8))


def iso_day(value: str) -> str:
    try:
        return date.fromisoformat(value[:10]).isoformat()
    except ValueError:
        return ''


def parse_feed(xml: bytes | str) -> list[dict]:
    root = ET.fromstring(xml)
    out = []
    for entry in root.findall('a:entry', NS):
        def find(name):
            return ' '.join(entry.findtext('a:' + name, default='', namespaces=NS).split())

        match = ID_PATTERN.search(find('id'))
        published = iso_day(find('published'))
        if not match or not published or not find('title'):
            continue
        authors = [' '.join((e.text or '').split()) for e in entry.findall('a:author/a:name', NS)]
        out.append({'arxiv': match[1], 'title': find('title'),
                    'authors': ', '.join(authors[:5]) + (' et al.' if len(authors) > 5 else ''),
                    'published': published, 'updated': iso_day(find('updated')) or published,
                    'paper': f'https://arxiv.org/abs/{match[1]}', 'abstract': find('summary')})
    if not out:
        raise ValueError('arXiv returned no usable entries')
    return out


def score_paper(p: dict) -> tuple[int, list[str]]:
    title = title_key(p['title'])
    blob = title + ' ' + title_key(p['abstract'])
    matched = [word for word in KEYWORDS if word in blob]
    score = sum(KEYWORDS[word] if word in title else KEYWORDS[word] // 2 for word in matched)
    # Reward explicit mechanisms, avoid papers that mention TTT only as a baseline.
    if 'test time training' in matched and re.search(
            r'\b(?:ttt|adaptation|updates?|optimizes?)\b', title + ' ' + blob.split('test time training', 1)[1][:50]):
        score += 1
    # Some papers call TTT "inference-time learning". For broader TTA
    # terms require a concrete update, not just a mention of adaptation.
    fast_memory = re.search(r'\bfast weights? (?:memor(?:y|ies)|layers?|updates?|learner)\b', blob)
    if fast_memory or ('fast weight' in matched and re.search(r'\b(?:ttt|at test time)\b', blob)):
        score = max(score, 4)
    elif 'fast weight' in title and not re.search(
            r'\b(?:recurrent|memory|memories|associative|test time|inference time|online learning)\b', blob):
        score = 0
    if 'test time training' in matched and re.search(
            r'\b(?:propose|introduce|present|use|apply|leverages?|via)\b.{0,65}\btest time training\b', blob):
        score = max(score, 4)
    mechanism = re.search(
        r'\b(?:updates? (?:\w+ ){0,5}(?:weights?|parameters?|model)|'
        r'(?:weights?|parameter|gradient) updates?|optimi[sz]\w* (?:\w+ ){0,6}parameters?|'
        r'policy optimization|row sparse fine tuning|fine tune (?:the )?model)\b', blob)
    negative = re.search(
        r'\b(?:training free|gradient free|parameter free|without updating|'
        r'(?:no|without|neither|nor|bypassing|avoiding) (?:\w+ ){0,5}'
        r'(?:parameter updates?|weight updates?|gradient updates?|fine tuning))\b', blob)
    if mechanism and not negative and score < 4:
        for term in ('inference time training', 'inference time learning', 'test time learning', 'test time fine tuning',
                     'test time finetuning', 'test time adaptation', 'test time reinforcement learning'):
            if term in (title if term in ('test time adaptation', 'test time reinforcement learning') else blob):
                matched.append(term)
                score = max(score, 4)
                break
    if negative and not ('test time training' in title or fast_memory):
        score = 0
    if any(w in title for w in ('test time scaling', 'test time compute', 'test time search')):
        if 'training' not in title and 'fast weight' not in title:
            score -= 8
    return score, matched


def merge_candidates(existing, incoming, curated, cutoff, today):
    combined = {p['arxiv']: p for p in existing if p['arxiv'] not in curated}
    added = 0
    for p in incoming:
        aid = p['arxiv']
        if aid in curated or not cutoff <= p['published'] <= today:
            continue
        score, keywords = score_paper(p)
        if score < 4:
            continue
        previous = combined.get(aid, {})
        if not previous:
            added += 1
        # Only store citation metadata. The original abstract stays at arXiv.
        combined[aid] = {
            'arxiv': aid, 'title': p['title'], 'authors': p['authors'],
            'published': p['published'], 'updated': p['updated'], 'paper': p['paper'],
            'keywords': keywords, 'first_seen': previous.get('first_seen', today), 'status': STATUS,
        }
    # Keep explicit TTT titles across future runs. The broad queue is still bounded.
    ordered = sorted(combined.values(), key=lambda p: (p['published'], p['arxiv']), reverse=True)
    queue = []
    broad = 0
    for p in ordered:
        if not HISTORY_TITLE.search(title_key(p['title'])):
            if broad >= 300:
                continue
            broad += 1
        queue.append(p)
    return queue, added


def blog_date(raw: str) -> str:
    if day := iso_day(raw):
        return day
    try:
        return parsedate_to_datetime(raw).date().isoformat()
    except (TypeError, ValueError, OverflowError):
        return ''


def parse_blog(xml: bytes | str, source: str, feed_url: str) -> list[dict]:
    root = ET.fromstring(xml)
    entries = root.findall('./{*}channel/{*}item') or root.findall('./{*}entry')
    posts = []
    usable = 0
    for entry in entries:
        def field(name):
            return (entry.findtext('{*}' + name) or '').strip()

        link = next((e.get('href') or e.text for e in entry.findall('{*}link')
                     if e.get('rel', 'alternate') == 'alternate'), '')
        if not link:
            continue
        url = urljoin(feed_url, link.strip())
        if not safe_url(url):
            continue
        parts = urlsplit(url)
        if parts.hostname.removeprefix('www.') != urlsplit(feed_url).hostname.removeprefix('www.'):
            continue
        url = urlunsplit(parts._replace(fragment=''))
        day = blog_date(field('published') or field('pubDate') or field('updated'))
        title = ' '.join(html.unescape(field('title')).split())
        if not title or not day:
            continue
        usable += 1
        excerpt = html.unescape(field('summary') or field('description') or field('content') or field('encoded'))
        if BLOG_PATTERN.search(title_key(title + ' ' + re.sub('<[^>]*>', ' ', excerpt[:600]))):
            posts.append({'title': title, 'url': url, 'date': day, 'source': source, 'status': STATUS})
    if not usable:
        raise ValueError('feed contained no dated, valid post links')
    return posts


def merge_blogs(existing, incoming, curated, cutoff, today):
    posts = []
    urls = {p['url'].rstrip('/') for p in curated}
    titles = {title_key(p['title']) for p in curated}
    for p in existing + [b for b in incoming if cutoff <= b['date'] <= today]:
        url = p['url'].rstrip('/')
        key = title_key(p['title'])
        if url not in urls and key not in titles and p.get('status') == STATUS:
            posts.append(p)
        urls.add(url)
        titles.add(key)
    return sorted(posts, key=lambda p: (p['date'], p['url']), reverse=True)[:150]


def download(url: str) -> bytes:
    req = Request(url, headers={'User-Agent': 'Awesome-TTT/2.0 (+https://github.com/Liyining-ai/awesome-ttt)'})
    for attempt in range(3):
        try:
            with urlopen(req, timeout=25) as response:
                content = response.read(5_000_001)
                if len(content) > 5_000_000:
                    raise ValueError('feed exceeds 5 MB')
                return content
        except (URLError, TimeoutError, ConnectionError):
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))


def fetch(max_results: int, cutoff: str, today: str, *, terms=QUERY) -> list[dict]:
    """Walk the submitted-date window sequentially, respecting arXiv's interval."""
    start = 0
    results = []
    query = f"({terms}) AND submittedDate:[{cutoff.replace('-', '')}0000 TO {today.replace('-', '')}2359]"
    for page in range(5):
        if page:
            time.sleep(3.2)
        params = urlencode({'search_query': query, 'start': start, 'max_results': max_results,
                            'sortBy': 'submittedDate', 'sortOrder': 'descending'})
        xml = download(API + '?' + params)
        root = ET.fromstring(xml)
        total = root.findtext('{*}totalResults')
        if total == '0' and not start:
            return []
        results.extend(parse_feed(xml))
        start += len(root.findall('a:entry', NS))
        if not total or start >= int(total):
            return results
    raise ValueError(f'arXiv hit the five-page limit at {start}/{total} records')


def openalex_url(cutoff, today):
    params = urlencode({
        'filter': (f'from_publication_date:{cutoff},to_publication_date:{today},'
                   'type:article|preprint,title.search:"test-time training"|"fast weights"'),
        'select': 'title,doi,publication_date,primary_location,authorships,type',
        'sort': 'publication_date:desc', 'per_page': 100,
    })
    return 'https://api.openalex.org/works?' + params


def openalex_papers(body: bytes) -> list[dict]:
    """Restrict DOI results to articles/preprints with a direct title match."""
    feed = json.loads(body)
    if not isinstance(feed, dict) or not isinstance(feed.get('results'), list):
        raise ValueError('Invalid OpenAlex response')
    if feed.get('meta', {}).get('count', 0) > len(feed['results']):
        raise ValueError('OpenAlex results exceeded one page. Reduce the date window.')
    papers = []
    for item in feed['results']:
        title = ' '.join((item.get('title') or '').split())
        url = (item.get('doi') or '').strip()
        day = iso_day(item.get('publication_date') or '')
        if item.get('type') not in ('preprint', 'article') or not day or not safe_url(url):
            continue
        if not re.match(r'^https://doi\.org/10\.\d{4,9}/.+', url):
            continue
        if url.casefold().startswith(('https://doi.org/10.48550/arxiv.', 'https://doi.org/10.34740/kaggle/')):
            continue
        if not re.search(r'\b(?:test time training|fast weight memor(?:y|ies))\b', title_key(title)):
            continue
        source = (item.get('primary_location') or {}).get('source') or {}
        venue = source.get('display_name') or 'OpenAlex'
        if venue.startswith('Zenodo ('):
            venue = 'Zenodo'
        authors = [(a.get('author') or {}).get('display_name') for a in item.get('authorships') or []]
        authors = [name for name in authors if name]
        papers.append({'title': title, 'date': day, 'url': url, 'venue': venue,
                       'authors': ', '.join(authors[:5]) + (' et al.' if len(authors) > 5 else ''),
                       'status': STATUS})
    return papers


def merge_dois(existing, incoming, papers, queue, cutoff, today):
    titles = {title_key(p['title']) for p in papers + queue}
    urls = {p.get('paper', '').casefold() for p in papers}
    merged = []
    for p in existing + [p for p in incoming if cutoff <= p['date'] <= today]:
        key, url = title_key(p['title']), p['url'].casefold()
        if key in titles or url in urls:
            continue
        merged.append(p)
        titles.add(key)
        urls.add(url)
    return sorted(merged, key=lambda p: (p['date'], p['url']), reverse=True)[:150]


def record_run(path, run_id, event, today, succeeded, total, papers, posts, historical=0, audit=''):
    """Save one bounded, linkable row per GitHub run, replacing retries."""
    if not run_id.isdigit() or event not in ('schedule', 'workflow_dispatch'):
        raise ValueError('Expected a scheduled or manually dispatched GitHub run')
    link = 'https://github.com/Liyining-ai/awesome-ttt/actions/runs/' + run_id
    trigger = 'Scheduled' if event == 'schedule' else 'Manual'
    header, rows = path.read_text(encoding='utf-8').split('<!-- RUNS -->\n', 1)
    paper_count = f'{papers} ({historical} historical)' if historical else str(papers)
    checks = f'{succeeded}/{total}' + (f' (history {audit})' if audit else '')
    row = f'| {today} | [{trigger}]({link}) | {checks} | {paper_count} | {posts} |'
    table = ['| Date | Trigger | Sources checked | New papers | New posts |', '| :--- | :--- | ---: | ---: | ---: |']
    prior = [s for s in rows.splitlines() if re.match(r'^\| \d{4}-', s) and f'({link})' not in s]
    path.write_text(header + '<!-- RUNS -->\n' + '\n'.join(table + [row] + prior[:29]) + '\n',
                    encoding='utf-8', newline='\n')


def scan(today, cutoff, limit, *, fixture=None, dry_run=False, data=DATA, report=False, backfill=False):
    papers = load_catalog(data / 'papers.json')
    curated = {p.get('arxiv') for p in papers}
    titles = {title_key(p['title']) for p in papers}
    blogs = load_catalog(data / 'blogs.json')
    sources = {} if fixture else {'OpenAlex': openalex_url(cutoff, today), **load_catalog(data / 'sources.json')}
    scans = load_catalog(data / 'last_scan.json')
    old_papers = load_catalog(data / 'candidates.json')
    old_dois = load_catalog(data / 'doi_candidates.json')
    old_posts = load_catalog(data / 'blog_candidates.json')
    before = research_index(papers, data)['items']
    previous_titles = {title_key(p['title']) for p in before}
    previous_urls = {p['url'].casefold() for p in before}
    incoming, dois, posts, failed = [], [], [], []
    for name, url in [('arXiv', API), *sources.items()]:
        try:
            if name == 'arXiv':
                incoming = parse_feed(fixture.read_bytes()) if fixture else fetch(limit, cutoff, today)
                count = len(incoming)
            elif name == 'OpenAlex':
                dois = openalex_papers(download(url))
                count = len(dois)
            else:
                found = parse_blog(download(url), name, url)
                posts.extend(found)
                count = len(found)
            scans[name] = today
            print(f'{name}: {count} {"entries" if name == "arXiv" else "matches"}')
        except (OSError, ValueError, ET.ParseError) as exc:
            failed.append(name)
            print(f'{name} failed, retaining prior data: {exc}', file=sys.stderr)
    total = 1 + len(sources)
    succeeded = total - len(failed)
    if len(failed) == total:
        raise RuntimeError('All sources failed. No files were changed.')
    # Treat the historical query independently. A failed audit must not lose
    # today's successful results or advance the last successful audit date.
    due = report and scans.get(HISTORY_KEY, '')[:7] != today[:7]
    history = []
    audit = ''
    if (backfill or due) and not fixture and 'arXiv' not in failed and cutoff > HISTORY_START:
        try:
            time.sleep(3.2)
            end = (date.fromisoformat(cutoff) - timedelta(days=1)).isoformat()
            rows = fetch(limit, HISTORY_START, end, terms=HISTORY_QUERY)
            history = [p for p in rows if HISTORY_TITLE.search(title_key(p['title']))
                       and HISTORY_START <= p['published'] < cutoff]
            scans[HISTORY_KEY] = today
            audit = 'checked'
            print(f'{HISTORY_KEY}: {len(history)} explicit titles through {end}')
        except (OSError, ValueError, ET.ParseError) as exc:
            failed.append(HISTORY_KEY)
            audit = 'failed'
            print(f'{HISTORY_KEY} failed, retaining prior data: {exc}', file=sys.stderr)
    recent = [p for p in incoming if cutoff <= p['published'] <= today]
    queue, _ = merge_candidates(old_papers, recent + history, curated, min(cutoff, HISTORY_START), today)
    unique = []
    for p in queue:
        key = title_key(p['title'])
        if key not in titles:
            unique.append(p)
            titles.add(key)
    doi_queue = merge_dois(old_dois, dois, papers, unique, cutoff, today)
    blog_queue = merge_blogs(old_posts, posts, blogs, cutoff, today)

    def additions(items):
        return sum(title_key(p['title']) not in previous_titles and
                   (p.get('url') or p['paper']).casefold() not in previous_urls for p in items)

    added, added_posts = additions(unique + doi_queue), additions(blog_queue)
    historical = additions(p for p in unique if p['published'] < cutoff)
    summary = (f'{succeeded}/{total} sources checked. New after deduplication: '
               f'{added} papers ({historical} historical), {added_posts} posts. Failed checks: {failed}')
    print(summary)
    print(f'Queues: {len(unique)} arXiv, {len(doi_queue)} DOI, {len(blog_queue)} blog posts.')
    if not dry_run and not fixture:
        for filename, records in [('candidates.json', unique), ('doi_candidates.json', doi_queue),
                                  ('blog_candidates.json', blog_queue), ('last_scan.json', scans)]:
            (data / filename).write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n',
                                         encoding='utf-8', newline='\n')
        if report:
            record_run(data.parent / 'DISCOVERY.md', os.environ['GITHUB_RUN_ID'], os.environ['GITHUB_EVENT_NAME'],
                       today, succeeded, total, added, added_posts, historical, audit)
            with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
                print(summary, file=f)
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--days', type=int, default=60)
    ap.add_argument('--max-results', type=int, default=200)
    ap.add_argument('--fixture', type=Path, help='read a local Atom fixture without network or writes')
    ap.add_argument('--report', action='store_true', help='write a GitHub Actions run summary and history')
    ap.add_argument('--backfill', action='store_true', help='also check older arXiv titles back to 2019')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    if not (1 <= args.days <= 365 and 1 <= args.max_results <= 300):
        ap.error('invalid lookback or result limit')
    today = datetime.now(LOCAL).date()
    failed = scan(today.isoformat(), (today - timedelta(days=args.days - 1)).isoformat(),
                  args.max_results, fixture=args.fixture, dry_run=args.dry_run, report=args.report,
                  backfill=args.backfill)
    if failed:
        sys.exit(2)  # Workflow publishes healthy sources first, then flags partial coverage.


if __name__ == '__main__':
    main()
