from pathlib import Path
import subprocess
import tempfile
import unittest

DECK = Path(__file__).resolve().parents[1]

class OccupancyTests(unittest.TestCase):
    def test_c11_and_independent_oracle(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, src in [('demo', DECK/'code/occupancy_demo.c'),
                              ('oracle', DECK/'tests/oracle.c')]:
                binary = Path(tmp)/name
                subprocess.run(['gcc','-std=c11','-Wall','-Wextra','-Wpedantic',
                                '-Werror','-fsanitize=undefined',
                                '-fno-sanitize-recover=all', str(src), '-o', str(binary)], check=True)
            def run(*args):
                return subprocess.check_output([str(Path(tmp)/args[0]), *args[1:]], text=True)
            self.assertIn('4122 valid cases', run('oracle'))
            self.assertEqual(run('demo','query'), 'count_at(20)=2\n')
            for mode, expected in [('base', '[0,5) count=1\n[5,25) count=2\n[25,30) count=1\npeak=2 min_free=2\npeak_interval=[5,25)\n'),
                                   ('changed','[0,5) count=1\n[5,10) count=2\n[10,15) count=3\n[15,25) count=2\n[25,30) count=1\npeak=3 min_free=1\npeak_interval=[10,15)\n'),
                                   ('custom','[0,5) count=1\n[5,15) count=0\n[15,20) count=1\n[20,30) count=0\npeak=1 min_free=3\npeak_interval=[0,5)\npeak_interval=[15,20)\n')]:
                self.assertEqual(run('demo',mode), 'direct\n'+expected+'events\n'+expected+'match\n')
            self.assertIn('empty\ndirect\n[0,30) count=0\npeak=0 min_free=4\npeak_interval=[0,30)',run('demo','boundary'))
            self.assertTrue(run('demo','boundary').endswith('overlap\ninvalid records\n'))

    def test_page_state_and_source_alignment(self):
        import re
        from html import unescape
        doc = (DECK/'index.html').read_text(encoding='utf-8')
        c = (DECK/'code/occupancy_demo.c').read_text(encoding='utf-8')
        ids = re.findall(r'<section class="slide"[^>]*data-page-id="([^"]+)"', doc)
        self.assertEqual(len(ids), 46)
        self.assertEqual(len(set(ids)), 46)
        self.assertEqual(ids[-1], 'homework')
        frames = re.findall(r'data-group-time="(\d+)" data-phase="check" data-count="(\d+)"', doc)
        self.assertEqual(frames, [('0','1'),('5','2'),('15','2'),('20','2'),('25','1'),('30','0')])
        self.assertEqual(len(re.findall(r'data-phase="predict"', doc)), 6)
        for func in ['count_at','build_events','sort_events']:
            snippet = re.search(r'static [^\n]+ '+func+r'\([^\n]*\n(?:.*\n)*?}', c).group(0)
            self.assertIn(snippet, unescape(doc))
        parts = re.findall(r'<pre data-code-part="scan-[12]"><code>(.*?)</code></pre>',doc,re.S)
        self.assertEqual(len(parts),2)
        snippet = re.search(r'static [^\n]+ scan_events\([^\n]*\n(?:.*\n)*?}', c).group(0)
        self.assertEqual('\n'.join(unescape(part) for part in parts),snippet)
        self.assertIn('第 7 章选择题（2）；第 8 章选择题（1）（12）（13）',doc)
        self.assertNotIn('t<e_i',doc)

    def test_algorithm_choice_table_and_popups(self):
        import re
        doc = (DECK/'index.html').read_text(encoding='utf-8')
        slide = re.search(r'<section class="slide" id="slide-30"[\s\S]*?</section>',doc).group(0)
        self.assertIn('<th scope="col">计算条件</th><th scope="col">建议方法</th><th scope="col">选择理由</th>',slide)
        self.assertEqual(re.findall(r'popovertarget="([^"]+)" popovertargetaction="show"',slide),
                         ['d022-example-query','d022-example-dense','d022-example-sparse','d022-example-teaching'])
        for key in ['query','dense','sparse','teaching']:
            self.assertIn(f'id="d022-example-{key}"',slide)
            self.assertIn(f'popovertarget="d022-example-{key}" popovertargetaction="hide"',slide)
        self.assertNotIn('<details',slide)

if __name__ == '__main__':
    unittest.main()
