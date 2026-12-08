"""Compile and run the actual C11 demo; independently check complete stdout."""
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

DECK=Path(__file__).resolve().parents[1]
RECORDS=[('08','09:00'),('15','13:00'),('03','10:30'),('09','16:00'),('05','14:00'),('12','13:00')]
BINARY=[['08'],['08','12','15'],['08','03'],['08','12','09'],['08','03','05'],['08','12']]

class CProgram(unittest.TestCase):
    def assert_output(self, s):
        lines=s.splitlines()
        self.assertEqual(len(lines),10)
        for label, expected in [('input',RECORDS),('sorted',sorted(RECORDS))]:
            line=next(x for x in lines if x.startswith(label+':'))
            self.assertEqual(line, label+':' + ''.join(f' E{i}({t})' for i,t in expected))
        self.assertEqual(lines[2],'comparisons=11 shifts=7 array_writes=12')
        total_s=total_b=0
        for j, ((i,_),binary) in enumerate(zip(RECORDS,BINARY)):
            seq=[k for k,_ in RECORDS[:j+1]]
            expected=f'E{i} sequential={len(seq)} binary={len(binary)} | '+\
                '->'.join('E'+k for k in seq)+' | '+'->'.join('E'+k for k in binary)
            self.assertEqual(lines[3+j],expected)
            total_s+=len(seq);total_b+=len(binary)
        self.assertEqual(lines[-1],f'total sequential={total_s} binary={total_b}')

    def test_compile_run_and_cross_check(self):
        with tempfile.TemporaryDirectory() as d:
            exe=Path(d)/'demo'
            subprocess.run(['gcc','-std=c11','-Wall','-Wextra','-Werror','-pedantic',
                            str(DECK/'code/activity_directory_demo.c'),'-o',str(exe)],check=True,timeout=30)
            run=subprocess.run([str(exe)],capture_output=True,text=True,check=True,timeout=5)
            self.assertEqual(run.stderr,'')
            self.assert_output(run.stdout)
            print('\nD023 C11 actual output:\n'+run.stdout,flush=True)
            selftest=subprocess.run([str(exe),'--self-test'],capture_output=True,text=True,check=True,timeout=5)
            self.assertEqual(selftest.stderr,'')
            self.assertIn('SELF-TEST PASS',selftest.stdout)
            print(selftest.stdout,flush=True)
            invalid=subprocess.run([str(exe),'--invalid'],capture_output=True,text=True,timeout=5)
            self.assertNotEqual(invalid.returncode,0)
            self.assertIn('usage:',invalid.stderr)
            # A same-length erroneous path must not be accepted merely because counts match.
            broken=run.stdout.replace('E08->E12->E15','E08->E09->E15',1)
            self.assertNotEqual(broken,run.stdout)
            with self.assertRaises(AssertionError):
                self.assert_output(broken)
            broken=run.stdout.replace('E05(14:00)','E05(13:00)',1)
            self.assertNotEqual(broken,run.stdout)
            with self.assertRaises(AssertionError):
                self.assert_output(broken)

if __name__=='__main__':
    unittest.main()
