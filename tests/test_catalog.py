import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from catalog import CATALOG, load_catalog, validate, paper_link, sorted_papers
from discover import parse_feed, merge_candidates, score_paper

class CatalogTest(unittest.TestCase):
    def test_catalog_valid(self):
        papers=load_catalog()
        self.assertGreaterEqual(len(papers),20)
        self.assertEqual([],validate(papers))
    def test_links_are_https(self):
        for p in load_catalog(): self.assertTrue(paper_link(p).startswith('https://'))
    def test_sorted(self):
        papers=sorted_papers(load_catalog())
        self.assertGreaterEqual(papers[0]['date'],papers[-1]['date'])
    def test_duplicate_detected(self):
        papers=load_catalog()
        self.assertTrue(any('duplicate id' in msg for msg in validate(papers+[papers[0]])))
    def test_invalid_url_detected(self):
        papers=load_catalog()
        changed={**papers[0],'code':'javascript:alert(1)'}
        self.assertTrue(any('HTTPS' in msg for msg in validate([changed])))
    def test_candidate_never_promoted(self):
        xml=(Path(__file__).parent/'fixtures/arxiv.xml').read_bytes()
        entries=parse_feed(xml)
        self.assertEqual(2,len(entries))
        self.assertEqual('2610.99999',entries[0]['arxiv'])
        self.assertLess(score_paper(entries[1])[0],4)
        queue,added=merge_candidates([],entries,set(),'2026-10-01','2026-11-01')
        self.assertEqual(1,added)
        self.assertEqual('UNVERIFIED — requires human review',queue[0]['status'])
        queue,added=merge_candidates(queue,entries,set(),'2026-10-01','2026-11-01')
        self.assertEqual(0,added)

if __name__=='__main__':unittest.main()
