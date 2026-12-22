"""Independent finite-oracle C11 checks: input, every distance, path, tree, boundary."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from case_model import V,E,H,R1,R2,K,N,NE,paths,spanning_trees,bfs,dfs,rounds,kruskal

ROOT=Path(__file__).resolve().parents[1]
ZERO=tuple((a,b,0 if (a,b)==('S','A') else w) for a,b,w in E)
CASES={'base':(V,E),'homework':(V,H),'closure':(V,R1),'disconnected':(V,R2),
       'kruskal-variant':(V,K),'migration':(N,NE),'zero':(V,ZERO)}
def parse_edges(s):
    return tuple((a,b,int(w)) for a,b,w in re.findall(r'([A-Z])-([A-Z])\((\d+)\)',s))

class DemoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.bin=Path(cls.temp.name)/'graph_demo'
        subprocess.run(['gcc','-std=c11','-Wall','-Wextra','-Werror','-pedantic',
                        str(ROOT/'code/graph_demo.c'),'-o',str(cls.bin)],check=True)
    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()
    def execute(self,*args,check=True):
        return subprocess.run([str(self.bin),*args],capture_output=True,text=True,check=check)
    def test_bad_modes(self):
        for args in [(),('bad',),('base','homework')]:
            p=self.execute(*args,check=False)
            self.assertEqual(p.returncode,2)
            self.assertIn('Usage:',p.stderr)
            self.assertEqual(p.stdout,'')
    def test_finite_oracle(self):
        for mode,(nodes,edges) in CASES.items():
            with self.subTest(mode=mode):
                text=self.execute(mode).stdout
                self.assertEqual(parse_edges(re.search(r'^Edges: (.*)$',text,re.M)[1]),edges)
                s,t=nodes[0],nodes[-1]
                edge_map={frozenset((a,b)):w for a,b,w in edges}
                for alg,measure,unit in [('BFS',lambda p,w:len(p)-1,'roads'),('Dijkstra',lambda p,w:w,'minutes')]:
                    values=dict(re.findall(r'([A-Z])=(\d+|INF)',re.search(rf'^{alg} values:(.*)$',text,re.M)[1]))
                    parents=dict(re.findall(r'([A-Z])=([A-Z-])',re.search(rf'^{alg} parents:(.*)$',text,re.M)[1]))
                    for v in nodes:
                        candidates=paths(nodes,edges,s,v)
                        expected=min((measure(p,w) for p,w in candidates),default=None)
                        self.assertEqual(values[v],str(expected) if expected is not None else 'INF')
                        if v==s or expected is None:
                            self.assertEqual(parents[v],'-');continue
                        chain=[v]
                        while chain[-1]!=s:
                            pred=parents[chain[-1]]
                            self.assertIn(pred,nodes);self.assertNotIn(pred,chain)
                            self.assertIn(frozenset((pred,chain[-1])),edge_map)
                            chain.append(pred)
                        route=tuple(reversed(chain))
                        cost=sum(edge_map[frozenset((a,b))] for a,b in zip(route,route[1:]))
                        self.assertEqual(measure(route,cost),expected)
                    raw=re.search(rf'^{alg} path: (.*)$',text,re.M)[1]
                    if values[t]=='INF': self.assertEqual(raw,'unreachable')
                    else:
                        route,val=raw.split('; ')
                        self.assertEqual(val,f'{unit}={values[t]}')
                        route=tuple(route.split('-'))
                        self.assertEqual(route[0],s);self.assertEqual(route[-1],t)
                        self.assertIn(route,[p for p,w in paths(nodes,edges,s,t) if measure(p,w)==int(values[t])])
                possible=list(spanning_trees(nodes,edges));opt=min((cost for _,cost in possible),default=None)
                for alg in ('Prim','Kruskal'):
                    row=re.search(rf'^{alg} edges:(.*)$',text,re.M)[1]
                    chosen=parse_edges(row)
                    for a,b,w in chosen:self.assertEqual(edge_map[frozenset((a,b))],w)
                    self.assertEqual(len(chosen),len({frozenset((a,b)) for a,b,w in chosen}))
                    if opt is None: self.assertIn('no spanning tree',row)
                    else:
                        self.assertEqual(len(chosen),len(nodes)-1)
                        self.assertEqual(sum(w for a,b,w in chosen),opt)
                        self.assertIn(f'total_cost={opt}',row)
                        self.assertIn({frozenset((a,b)) for a,b,w in chosen},
                                      [{frozenset((a,b)) for a,b,w in es} for es,cost in possible if cost==opt])
    def test_exact_teaching_ties_and_rejection(self):
        b=self.execute('base').stdout;h=self.execute('homework').stdout
        for expect in ['BFS order: S A B C T','BFS parents: S=- A=S B=S C=A T=A',
                       'Dijkstra order: S B C A T','Dijkstra parents: S=- A=S B=S C=B T=C']:
            self.assertIn(expect,b)
        self.assertIn('Dijkstra parents: S=- A=S B=S C=A T=A',h)
        self.assertIn('Kruskal reject: B-C(2)',self.execute('kruskal-variant').stdout)
        self.assertNotIn('Kruskal reject:',b)
    def test_python_states(self):
        self.assertEqual(bfs(V,E),(tuple('SABCT'),(0,1,1,2,2),(None,'S','S','A','A')))
        self.assertEqual(dfs(V,E),(tuple('SACBT'),(None,'S','C','A','C')))
        self.assertEqual(tuple(s['total'] for s in kruskal(E)),(2,4,6,9))
        self.assertEqual(tuple(s['used'][-1] for s in rounds('dijkstra')[1:]),tuple('SBCAT'))
        self.assertEqual(tuple(s['used'][-1] for s in rounds('prim')[1:]),tuple('SBCTA'))

if __name__=='__main__':unittest.main(verbosity=2)
