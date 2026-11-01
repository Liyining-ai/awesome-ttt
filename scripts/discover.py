#!/usr/bin/env python3
"""Discover plausible new TTT preprints. Unverified suggestions only.

Use: python3 scripts/discover.py --days 30 --max-results 150
     python3 scripts/discover.py --fixture tests/fixtures/arxiv.xml --dry-run
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from catalog import ROOT, load_catalog

API = 'https://export.arxiv.org/api/query'
QUERY = 'all:"test-time training" OR all:"test time training" OR ti:"fast weights" OR ti:"test-time memory"'
NS = {'a':'http://www.w3.org/2005/Atom'}
ID_PATTERN = re.compile(r'(\d{4}\.\d{4,5})(?:v\d+)?$')
KEYWORDS = {
    'test-time training': 7, 'test time training': 7, 'test-time learning': 4,
    'ttt layer': 5, 'fast weight': 3, 'fast-weight': 3, 'nonlinear memory': 2,
    'online learning': 1, 'recurrent memory': 2, 'long-context': 1,
}


def parse_feed(xml: bytes | str) -> list[dict]:
    root = ET.fromstring(xml)
    out = []
    for entry in root.findall('a:entry', NS):
        find = lambda name: (entry.findtext('a:'+name, default='', namespaces=NS) or '').strip()
        raw_id = find('id')
        match = ID_PATTERN.search(raw_id)
        if not match: continue
        title = re.sub(r'\s+', ' ', find('title'))
        abstract = re.sub(r'\s+', ' ', find('summary'))
        authors = [re.sub(r'\s+', ' ', e.text or '').strip() for e in entry.findall('a:author/a:name', NS)]
        out.append({'arxiv': match.group(1), 'title': title,
                    'authors': ', '.join(authors[:5]) + (' et al.' if len(authors) > 5 else ''),
                    'published': find('published')[:10], 'updated': find('updated')[:10],
                    'paper': f'https://arxiv.org/abs/{match.group(1)}',
                    'abstract': abstract})
    return out


def score_paper(p: dict) -> tuple[int, list[str]]:
    title = p['title'].lower()
    blob = (p['title']+' '+p['abstract']).lower()
    matched = [word for word in KEYWORDS if word in blob]
    score = sum(weight if word in title else max(1, weight//2) for word,weight in KEYWORDS.items() if word in blob)
    # Do not treat generic test-time compute/reasoning as in-scope without learning signals.
    excluded = ('test-time scaling', 'test time compute', 'test-time search')
    if any(phrase in title for phrase in excluded) and not any(x in title for x in ('training','fast weight','fast-weight')):
        score -= 8
    return score, matched


def fetch(max_results: int) -> bytes:
    params = urlencode({'search_query': QUERY, 'start': 0, 'max_results': max_results,
                        'sortBy':'lastUpdatedDate','sortOrder':'descending'})
    req = Request(API+'?'+params, headers={'User-Agent':'awesome-ttt-research-tracker/1.0 (GitHub community catalog)',
                                          'Accept':'application/atom+xml'})
    with urlopen(req, timeout=35) as response:
        return response.read()


def merge_candidates(existing: list[dict], incoming: list[dict], curated: set[str], cutoff: str, today: str) -> tuple[list[dict], int]:
    combined = {p['arxiv']: p for p in existing if p.get('arxiv') not in curated}
    added = 0
    for p in incoming:
        aid = p['arxiv']
        if aid in curated or aid in combined: continue
        if max(p.get('published',''),p.get('updated','')) < cutoff: continue
        score, keywords = score_paper(p)
        if score < 4: continue
        combined[aid] = {
            'arxiv': aid, 'title': p['title'], 'authors': p['authors'],
            'published': p['published'], 'updated': p['updated'],
            'paper': p['paper'], 'summary': p['abstract'][:550],
            'keywords': keywords, 'match_score': score, 'first_seen': today,
            'status': 'UNVERIFIED — requires human review'
        }
        added += 1
    return sorted(combined.values(), key=lambda p:(p.get('published',''),p['arxiv']), reverse=True)[:300], added


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--days', type=int, default=21)
    ap.add_argument('--max-results', type=int, default=150)
    ap.add_argument('--fixture', type=Path, help='read an arXiv Atom fixture instead of the public API')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    if not (1 <= args.days <= 365 and 1 <= args.max_results <= 300): ap.error('invalid lookback or result limit')
    now = datetime.now(timezone.utc)
    cutoff = (now-timedelta(days=args.days)).date().isoformat()
    data_path = ROOT/'data/candidates.json'
    try:
        contents = args.fixture.read_bytes() if args.fixture else fetch(args.max_results)
        feed = parse_feed(contents)
    except Exception as exc:
        print(f'arXiv discovery FAILED (catalog was NOT modified): {exc}', file=sys.stderr)
        sys.exit(2)
    if not feed:
        print('arXiv returned no entries; not overwriting candidate data.', file=sys.stderr)
        sys.exit(3)
    existing = json.loads(data_path.read_text(encoding='utf-8')) if data_path.exists() else []
    curated = {p['arxiv'] for p in load_catalog() if p.get('arxiv')}
    output, added = merge_candidates(existing, feed, curated, cutoff, now.date().isoformat())
    if not args.dry_run:
        data_path.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
    print(f'Fetched {len(feed)} entries; added {added} unverified candidates; {len(output)} retained.' + (' (dry run)' if args.dry_run else ''))

if __name__ == '__main__':main()
