import unittest,sys,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'tools/deck'))
from build import load_deck,render_document
from components import contract_checks
from headers import header_checks
DECK=Path(__file__).resolve().parents[1];mod=load_deck(DECK)
IDS='cover outline part-organization activity-records operation-contract record-key-position task-information hash-mapping heap-priority part-ordering lookup-organizations sequential-search-trace binary-search-trace time-range-query sorting-contract insertion-sort sorting-cost-counts c11-insertion-validation repeated-lookup-cost asl-and-break-even ordering-summary part-dynamic-maintenance ordered-array-update bst-avl-recall avl-time-index avl-insert-e07 hash-delete-tombstone min-heap-boundary dual-index-architecture dual-index-update part-cost-and-choice workload-cost-model operation-comparison complexity-conditions static-dynamic-workloads choice-exact-lookup choice-time-range choice-next-activity transfer-literature-catalog summary-and-homework'.split()
class Slides(unittest.TestCase):
    def test_page_ids(self):self.assertEqual([p['id'] for p in mod.COURSE.pages],IDS)
    def test_contract(self):
        checks=contract_checks(mod.COURSE,mod.SLIDES)
        self.assertEqual([x for x in checks if x['status']!='pass'],[])
    def test_build_headers(self):
        doc,n=render_document(DECK);self.assertEqual(n,40)
        self.assertEqual(doc,(DECK/'index.html').read_text())
        self.assertEqual([x for x in header_checks(doc) if x['status']!='pass'],[])
    def test_plan(self):self.assertIn(mod.COURSE.page_plan_markdown(),(DECK/'README.md').read_text())
    def test_answers(self):
        for p,slide in zip(mod.COURSE.pages,mod.SLIDES):
            if p['role']=='exercise':
                self.assertIn('data-task-input',slide[1]);self.assertIn('data-task-prompt',slide[1]);self.assertIn('data-task-answer',slide[1]);self.assertNotRegex(slide[1],r'<details[^>]*\bopen\b')
    def test_publication_blocker(self):
        from check_homework import is_homework_title, check_page
        title,body,_=mod.SLIDES[39]
        self.assertTrue(is_homework_title(title))
        self.assertIn('<strong>正式作业 A：',body)
        self.assertIn('<strong>正式作业 B：',body)
        self.assertIn('href="../../assignments/homework-guide.md"',body)
        self.assertIn('本页不能作为正式布置',body)
        self.assertEqual(check_page(DECK,title,body),['D023: no concrete textbook exercise type'])
        self.assertIn('code/activity_directory_demo.c',mod.SLIDES[17][1])
        self.assertIn('code/activity_directory_demo.c',body)
if __name__=='__main__':unittest.main()
