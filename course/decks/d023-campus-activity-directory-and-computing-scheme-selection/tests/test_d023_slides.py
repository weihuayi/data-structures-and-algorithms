import unittest,sys,re,subprocess,tempfile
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
    def test_storyboard_ids_and_roles(self):
        story=(DECK/'storyboard.md').read_text(encoding='utf-8')
        rows=re.findall(r'^\|\s*`([a-z][a-z0-9_-]*)`\s*／\s*(\d+)\s*\|',story,re.M)
        self.assertEqual(rows,[(key,str(n)) for n,key in enumerate(IDS,1)])
        self.assertEqual([p['id'] for p in mod.COURSE.pages if p['role']=='exercise'],
                         [IDS[n-1] for n in (12,13,16,23,26,27,30,39)])
        self.assertEqual([p['id'] for p in mod.COURSE.pages if p['role']=='section'],
                         [IDS[n-1] for n in (3,10,22,31)])

    def test_c11_page_contract(self):
        page=mod.COURSE.pages[17]
        self.assertEqual(page['id'],'c11-insertion-validation')
        self.assertEqual(page['role'],'content')
        for item in ('预测','执行','核对'):
            self.assertIn(item,page['goal'])
        body=mod.SLIDES[17][1]
        # Commands, records and prediction instructions must precede the closed result panel.
        self.assertEqual(page['activity'],'预测、运行、核对与解释')
        visible,answer=body.split('<details><summary>核对答案与理由</summary>',1)
        for item in ('先预测、再运行、核对与解释','gcc -std=c11','./d023_demo',
                     'href="code/activity_directory_demo.c"','E08','E15','E03','E09','E05','E12'):
            self.assertIn(item,visible)
        for item in ('11 / 7 / 12','21 / 14','1、3、2、3、3、2'):
            self.assertIn(item,answer)
            self.assertNotIn(item,visible)
        self.assertNotIn('popover',body)
        self.assertNotRegex(body,r'<details[^>]*\bopen\b')
        self.assertIn('d23-c11-results',answer)
        self.assertIn('E03、E05、E08、E09、E12、E15',answer)
        self.assertIn('将预测与实测逐项核对',answer)
        self.assertEqual(body.count('<details'),1)

    def test_expected_cost_model(self):
        from fractions import Fraction
        body=mod.SLIDES[19][1]
        visible,derivation=body.split('<details><summary>查看阈值计算</summary>',1)
        for item in ('数据保持不变','成功查找','等概率','第17页','第19页',
                     '11 次关键字比较','12 次数组元素写入',
                     'A：原数组顺序查找','B：先排序再折半查找','期望总代价',
                     r'\(21/6=3.5\)',r'\(14/6=\frac{7}{3}\)',
                     r'\(3.5q\)',r'\(11+\frac{7}{3}q\)',r'\((11+12)+\frac{7}{3}q\)',
                     r'\(q\ge 10\)',r'\(q\ge 20\)','不是运行时间'):
            self.assertIn(item,visible)
        self.assertNotIn('批次',body)
        self.assertNotIn('popover',body)
        self.assertIn(r'q>\frac{66}{7}',derivation)
        self.assertIn(r'q>\frac{138}{7}',derivation)
        # Independently enumerate search depths of the six original IDs.
        ids=[8,15,3,9,5,12]
        ordered=sorted(ids)
        seq=sum(ids.index(x)+1 for x in ids)
        def binary_count(target):
            lo,hi,count=0,len(ordered)-1,0
            while lo<=hi:
                mid=(lo+hi)//2; count+=1
                if ordered[mid]==target:return count
                if ordered[mid]<target:lo=mid+1
                else:hi=mid-1
            raise AssertionError('missing ID')
        delta=Fraction(seq-sum(binary_count(x) for x in ids),len(ids))
        self.assertEqual(delta,Fraction(7,6))
        # Independent insertion-sort operation counts, including final array writes.
        a=ids[:]; comparisons=writes=0
        for i in range(1,len(a)):
            x=a[i];j=i-1
            while j>=0:
                comparisons+=1
                if a[j]<=x:break
                a[j+1]=a[j];writes+=1;j-=1
            a[j+1]=x;writes+=1
        self.assertEqual((comparisons,writes),(11,12))
        for setup,threshold in ((comparisons,10),(comparisons+writes,20)):
            self.assertLessEqual(delta*(threshold-1),setup)
            self.assertGreater(delta*threshold,setup)

    def test_publication_contract(self):
        from check_homework import is_homework_title, check_page, labels
        title,body,_=mod.SLIDES[39]
        self.assertEqual([i for i,(t,_,_) in enumerate(mod.SLIDES,1) if is_homework_title(t)],[40])
        self.assertEqual(mod.COURSE.pages[39]['role'],'closing')
        self.assertEqual(labels(body),{'A','B'})
        self.assertIn('href="../../assignments/homework-guide.md"',body)
        self.assertTrue((DECK/'../../assignments/homework-guide.md').is_file())
        for text in ('过程记录','飞书','本地运行','无需 GitHub 推送','预测','实测','解释',
                     'href="code/activity_directory_demo.c"'):
            self.assertIn(text,body)
        self.assertEqual(check_page(DECK,title,body),[])
        self.assertNotIn('待核定',body)
        self.assertNotIn('本页不能作为正式布置',body)
        self.assertIn('code/activity_directory_demo.c',mod.SLIDES[17][1])

    def test_r04_textbook_assignment_and_course_overlap(self):
        body=mod.SLIDES[39][1]
        self.assertIn('第 8 章选择题 (14)',body)
        self.assertIn('教材第 329 页',body)
        self.assertIn('D020 选做',body)
        resolution=(DECK/'r04-r05-resolution.md').read_text(encoding='utf-8')
        self.assertIn('未附官方答案解析',resolution)
        self.assertIn('独立推演',resolution)
        d020=(DECK.parent/'d020-selection-merge-and-synthesis'/'slides.py').read_text(encoding='utf-8')
        self.assertIn('第 8 章选择题 <strong>(8)(11)(13)</strong>',d020)
        self.assertIn('选做不提交：选择题 (10)(12)(14)(15)',d020)
        # Q14 is not in D020's formal A assignment; it remains explicitly optional there.

    def test_r05_workload_budget_and_evidence_boundary(self):
        spec=(DECK/'implementation-spec.md').read_text(encoding='utf-8')
        resolution=(DECK/'r04-r05-resolution.md').read_text(encoding='utf-8')
        self.assertIn('66–100 分钟',spec)
        self.assertIn('R05-A',resolution)
        self.assertIn('R05-B',resolution)
        self.assertIn('不是实际学生耗时证据',resolution)

    def test_professional_support_contract(self):
        bodies=[x[1] for x in mod.SLIDES]
        ids=re.findall(r'data-knowledge-popup="([^"]+)"',''.join(bodies))
        self.assertCountEqual(ids,['avl','cost','o3','o4','o56','definitions'])
        self.assertNotIn('核对理由',''.join(bodies))
        self.assertIn('核对答案与理由',bodies[6])
        self.assertIn(r'O(n \log n)',bodies[32])
        self.assertIn(r'O(m+n)',bodies[32])
        self.assertIn('扩容',bodies[32])
        self.assertIn(r'c_1,c_2>0',bodies[33])
        self.assertIn('不要求概率模型',bodies[33])
        self.assertIn('(year, record_id)',bodies[38])
        self.assertIn('DOI 到 record_id 集合',bodies[38])
    def test_t54_comprehensive_review_clarifications(self):
        bodies=[x[1] for x in mod.SLIDES]
        self.assertIn('按 id 升序排序',bodies[17])
        self.assertIn('按 ID 升序排序结果',bodies[39])
        self.assertIn('W 表示工作负载',bodies[31])
        self.assertIn(r'\mathbf C(W;S_0)',bodies[31])
        self.assertIn('代价向量',bodies[31])
        self.assertIn('最小堆按 ID 定位最坏',bodies[32])
        self.assertIn('ID→堆位置索引',bodies[32])
        self.assertIn('橙色结点标出本次左旋涉及',bodies[25])
        self.assertIn('Digital Object Identifier',bodies[38])
        self.assertIn('缺失 DOI 的记录仍进入年份索引',bodies[38])
        self.assertIn('重复收录',bodies[38])

    def test_discovery_failure_exit(self):
        # Exercise the same unittest discovery exit convention used by CI.
        # This is an isolated negative fixture, not a failure of the real deck.
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'test_fault.py'
            path.write_text('import unittest\nclass Fault(unittest.TestCase):\n    def test_failure(self): self.assertEqual(1, 2)\n',encoding='utf-8')
            result=subprocess.run([sys.executable,'-m','unittest','discover','-s',d,'-v'],
                                  capture_output=True,text=True,timeout=10)
            self.assertEqual(result.returncode,1)
            self.assertIn('FAILED (failures=1)',result.stderr)

if __name__=='__main__':unittest.main()
