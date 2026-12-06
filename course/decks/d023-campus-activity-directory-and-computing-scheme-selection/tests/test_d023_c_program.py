import unittest,subprocess,tempfile,re
from pathlib import Path
DECK=Path(__file__).resolve().parents[1]
class CProgram(unittest.TestCase):
    def test_compile_run_and_cross_check(self):
        with tempfile.TemporaryDirectory() as d:
            exe=Path(d)/'demo'
            subprocess.run(['gcc','-std=c11','-Wall','-Wextra','-Werror','-pedantic',str(DECK/'code/activity_directory_demo.c'),'-o',str(exe)],check=True)
            s=subprocess.check_output([str(exe)],text=True)
            self.assertIn('SELF-TEST PASS',subprocess.check_output([str(exe),'--self-test'],text=True))
            self.assertIn('comparisons=11 shifts=7 array_writes=12',s)
            expected=[('08',1,1),('15',2,3),('03',3,2),('09',4,3),('05',5,3),('12',6,2)]
            self.assertEqual([(i,int(a),int(b)) for i,a,b in re.findall(r'^E(\d+) sequential=(\d+) binary=(\d+)',s,re.M)],expected)
            self.assertIn('sorted: E03(10:30) E05(14:00) E08(09:00) E09(16:00) E12(13:00) E15(13:00)',s)
            self.assertIn('total sequential=21 binary=14',s)
if __name__=='__main__':unittest.main()
