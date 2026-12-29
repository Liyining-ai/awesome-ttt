"""Catalog validation and rendering utilities. Standard library only."""
from __future__ import annotations
import json
import re
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'data/papers.json'
CATEGORIES = (
    'Architecture & Fast Weights', 'Efficient & Parallel TTT',
    'End-to-End & In-Place', 'Theory & Analysis', 'Applications',
    'Foundations & TTA', 'Related Neural Memory',
)
TRACKS = ('core', 'foundation', 'related')
TAGS = frozenset('agents adaptation adaptation-policy delta-rule diffusion distribution-shift exact-recurrence fast-weights framework kv-binding language-modeling large-chunk linear-attention long-context meta-learning moe multimodal neural-memory next-token-prediction nonlinear-memory online-learning optimization parallelism personalization pretrained-llm retrieval selective-memory shared-memory theory video vision world-model'.split())
ID_PATTERN = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
DATE_PATTERN = re.compile(r'^20\d\d-(?:0[1-9]|1[0-2])(?:-(?:0[1-9]|[12]\d|3[01]))?$')
ARXIV_PATTERN = re.compile(r'^\d{4}\.\d{4,5}$')


def load_catalog(path: Path = CATALOG) -> list[dict]:
    return json.loads(path.read_text(encoding='utf-8'))


def paper_link(p: dict) -> str:
    return p.get('paper') or f"https://arxiv.org/abs/{p['arxiv']}"


def validate(papers: list[dict]) -> list[str]:
    errors = []
    if not isinstance(papers, list):
        return ['root must be a list']
    ids, arxiv_ids, titles = set(), set(), set()
    required = ('id', 'title', 'authors', 'date', 'venue', 'category', 'track', 'tags', 'summary', 'featured')
    for index, p in enumerate(papers):
        if not isinstance(p, dict):
            errors.append(f'#{index}: record must be a dictionary'); continue
        name = p.get('id', f'#{index}')
        for field in required:
            if field not in p:
                errors.append(f'{name}: missing {field}')
        if not isinstance(p.get('id'), str) or not ID_PATTERN.fullmatch(p['id']):
            errors.append(f'{name}: invalid id')
        if name in ids: errors.append(f'{name}: duplicate id')
        ids.add(name)
        for field in ('title', 'authors', 'venue', 'summary'):
            if not isinstance(p.get(field), str) or not p[field].strip():
                errors.append(f'{name}: invalid {field}')
        if isinstance(p.get('title'), str):
            title = title_key(p['title'])
            if title in titles: errors.append(f'{name}: duplicate title')
            titles.add(title)
        if 'model' in p and (not isinstance(p['model'], str) or not p['model'].strip()):
            errors.append(f'{name}: invalid model')
        aliases = p.get('aliases', [])
        if not isinstance(aliases, list) or any(not isinstance(a, str) or not a.strip() for a in aliases):
            errors.append(f'{name}: invalid aliases')
        if not isinstance(p.get('date'), str) or not DATE_PATTERN.fullmatch(p['date']):
            errors.append(f'{name}: invalid date')
        if p.get('category') not in CATEGORIES: errors.append(f'{name}: unknown category')
        if p.get('track') not in TRACKS: errors.append(f'{name}: unknown track')
        if type(p.get('featured')) is not bool: errors.append(f'{name}: featured must be bool')
        if not isinstance(p.get('tags'), list) or not p['tags'] or any(not isinstance(t, str) or t not in TAGS for t in p['tags']):
            errors.append(f'{name}: tags must be a nonempty list of allowed tags')
        elif len(set(p['tags'])) != len(p['tags']):
            errors.append(f'{name}: duplicate tags')
        aid = p.get('arxiv')
        if not aid and not p.get('paper'): errors.append(f'{name}: paper URL or arxiv ID required')
        if aid:
            if not isinstance(aid, str) or not ARXIV_PATTERN.fullmatch(aid):
                errors.append(f'{name}: invalid arxiv ID')
            if aid in arxiv_ids: errors.append(f'{name}: duplicate arxiv ID')
            arxiv_ids.add(aid)
        for field in ('code', 'project', 'paper'):
            value = p.get(field, '')
            if not isinstance(value, str):
                errors.append(f'{name}: invalid URL type in {field}')
            elif value and not safe_url(value):
                errors.append(f'{name}: {field} must be an HTTPS URL without embedded credentials')
    return errors


def sorted_papers(papers: list[dict]) -> list[dict]:
    return sorted(papers, key=lambda p: (p['date'], p['id']), reverse=True)


def stats(papers: list[dict]) -> dict:
    return {'total': len(papers), 'core': sum(p['track'] == 'core' for p in papers),
            'code': sum(bool(p.get('code')) for p in papers),
            'years': dict(sorted(Counter(p['date'][:4] for p in papers).items())),
            'categories': dict(Counter(p['category'] for p in papers)),
            'tracks': dict(Counter(p['track'] for p in papers))}

def display_title(p: dict) -> str:
    """Expose the model name without changing the canonical title used for deduplication."""
    title = re.sub(r'\$?\^(?:\\text)?\{?([0-9]+)\}?\$?', lambda m: m[1].translate(
        str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')), p['title'])
    return f"{p['model']} · {title}" if p.get('model') else title


def title_key(title: str) -> str:
    title = re.sub(r'\\text\{([^{}]+)\}', r'\1', title)
    title = re.sub(r'\$?\^\{?([0-9]+)\}?\$?', r'\1', title)
    return re.sub(r'[\W_]+', ' ', unicodedata.normalize('NFKC', title).casefold()).strip()


def safe_url(value: str) -> bool:
    if not isinstance(value, str) or re.search(r'[\s\\\x00-\x1f]', value):
        return False
    try:
        parts = urlsplit(value)
        return (parts.scheme == 'https' and bool(parts.hostname) and parts.username is None
                and parts.port in (None, 443))
    except ValueError:
        return False


def research_index(papers: list[dict], data: Path = ROOT / 'data') -> dict:
    """Create a common display format while keeping the four input lists independent."""
    by_id = {p['id']: p for p in papers}
    rows = [dict(p, kind='paper', curated=True, url=paper_link(p)) for p in papers]
    ids = {p.get('arxiv') for p in papers}
    titles = {title_key(p['title']) for p in papers}
    for p in load_catalog(data / 'candidates.json'):
        aid = p['arxiv']
        if not ARXIV_PATTERN.fullmatch(aid):
            raise ValueError('Invalid candidate arXiv ID')
        if aid in ids or title_key(p['title']) in titles:
            continue
        ids.add(aid)
        titles.add(title_key(p['title']))
        rows.append(dict(kind='paper', curated=False, arxiv=aid, title=p['title'],
                         authors=p['authors'], date=p['published'], venue='arXiv',
                         tags=p['keywords'], url=f'https://arxiv.org/abs/{aid}'))

    paper_urls = {row['url'].casefold() for row in rows}
    for p in load_catalog(data / 'doi_candidates.json'):
        url = p['url']
        if not safe_url(url) or not url.startswith('https://doi.org/10.'):
            raise ValueError('Invalid candidate DOI link')
        if url.casefold() in paper_urls or title_key(p['title']) in titles:
            continue
        titles.add(title_key(p['title']))
        paper_urls.add(url.casefold())
        rows.append(dict(kind='paper', curated=False, url=url, title=p['title'],
                         authors=p['authors'], date=p['date'], venue=p['venue']))

    urls, titles = set(), set()
    for name, curated in [('blogs', True), ('blog_candidates', False)]:
        for post in load_catalog(data / (name + '.json')):
            url, key = post['url'].rstrip('/'), title_key(post['title'])
            if not safe_url(post['url']) or not post['source'].strip():
                raise ValueError('Invalid blog source or URL')
            if url in urls or key in titles:
                if curated:
                    raise ValueError('Duplicate curated blog')
                continue
            urls.add(url)
            titles.add(key)
            row = dict(kind='blog', title=post['title'], venue=post['source'],
                       curated=curated, date=post['date'], url=post['url'])
            if curated:
                row['summary'] = post['summary']
                if pid := post.get('paper_id'):
                    row['relatedPaper'] = paper_link(by_id[pid])
                    row['category'] = by_id[pid]['category']
                    row['tags'] = by_id[pid]['tags']
            rows.append(row)

    for row in rows:
        day = row['date']
        if not row['title'].strip() or not DATE_PATTERN.fullmatch(day):
            raise ValueError(f"Invalid metadata for {row['url']}")
        date.fromisoformat(day if len(day) == 10 else day + '-01')
    scans = load_catalog(data / 'last_scan.json')
    sources = ['arXiv', 'OpenAlex', *load_catalog(data / 'sources.json')]
    return {'items': sorted(rows, key=lambda p: p['date'], reverse=True),
            'scans': {s: scans.get(s) for s in sources}, 'categories': list(CATEGORIES)}
