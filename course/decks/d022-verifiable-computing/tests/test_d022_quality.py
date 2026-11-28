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

if __name__ == '__main__':
    unittest.main()
