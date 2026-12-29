#!/usr/bin/env python3
"""Daily arXiv and research blog discovery. Only unreviewed queues are writable."""
from __future__ import annotations

import argparse
import html
import json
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

from catalog import ROOT, load_catalog, safe_url, title_key

DATA = ROOT / 'data'
API = 'https://export.arxiv.org/api/query'
QUERY = ('ti:"test-time training" OR abs:"test-time training" OR ti:"test time training" '
         'OR abs:"test time training" OR ti:"fast weights" OR ti:"fast weight" OR ti:"TTT"')
NS = {'a': 'http://www.w3.org/2005/Atom'}
ID_PATTERN = re.compile(r'/abs/(\d{4}\.\d{4,5})(?:v\d+)?$')
KEYWORDS = {
    'test time training': 7, 'test time learning': 4, 'ttt layer': 5, 'fast weight': 4,
    'nonlinear memory': 2, 'recurrent memory': 2, 'long context': 1,
}
BLOG_PATTERN = re.compile(
    r'\b(?:test time (?:training|learning|memorization)|ttt (?:layers?|e2e|mlp|linear)|'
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
    return sorted(combined.values(), key=lambda p: (p['published'], p['arxiv']), reverse=True)[:300], added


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
        excerpt = html.unescape(field('summary') or field('description'))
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


def fetch(max_results: int) -> bytes:
    params = urlencode({'search_query': QUERY, 'start': 0, 'max_results': max_results,
                        'sortBy': 'submittedDate', 'sortOrder': 'descending'})
    return download(API + '?' + params)


def scan(today, cutoff, limit, *, fixture=None, dry_run=False, data=DATA):
    papers = load_catalog(data / 'papers.json')
    curated = {p.get('arxiv') for p in papers}
    titles = {title_key(p['title']) for p in papers}
    blogs = load_catalog(data / 'blogs.json')
    sources = {} if fixture else load_catalog(data / 'sources.json')
    scans = load_catalog(data / 'last_scan.json')
    old_papers = load_catalog(data / 'candidates.json')
    old_posts = load_catalog(data / 'blog_candidates.json')
    incoming, posts, failed = [], [], []
    for name, url in [('arXiv', API), *sources.items()]:
        try:
            if name == 'arXiv':
                incoming = parse_feed(fixture.read_bytes() if fixture else fetch(limit))
                count = len(incoming)
            else:
                found = parse_blog(download(url), name, url)
                posts.extend(found)
                count = len(found)
            scans[name] = today
            print(f'{name}: {count} {"entries" if name == "arXiv" else "matches"}')
        except (OSError, ValueError, ET.ParseError) as exc:
            failed.append(name)
            print(f'{name} failed, retaining prior data: {exc}', file=sys.stderr)
    if len(failed) == 1 + len(sources):
        raise RuntimeError('All sources failed. No files were changed.')
    queue, _ = merge_candidates(old_papers, incoming, curated, cutoff, today)
    queue = [p for p in queue if title_key(p['title']) not in titles]
    blog_queue = merge_blogs(old_posts, posts, blogs, cutoff, today)
    if not dry_run and not fixture:
        for filename, records in [('candidates.json', queue), ('blog_candidates.json', blog_queue),
                                  ('last_scan.json', scans)]:
            (data / filename).write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n',
                                         encoding='utf-8', newline='\n')
    print(f'{len(queue)} candidate papers, {len(blog_queue)} candidate posts. Failed sources: {failed}')
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--days', type=int, default=60)
    ap.add_argument('--max-results', type=int, default=200)
    ap.add_argument('--fixture', type=Path, help='read a local Atom fixture without network or writes')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    if not (1 <= args.days <= 365 and 1 <= args.max_results <= 300):
        ap.error('invalid lookback or result limit')
    today = datetime.now(LOCAL).date()
    failed = scan(today.isoformat(), (today - timedelta(days=args.days)).isoformat(),
                  args.max_results, fixture=args.fixture, dry_run=args.dry_run)
    if failed:
        sys.exit(2)  # Workflow publishes healthy sources first, then flags partial coverage.


if __name__ == '__main__':
    main()
