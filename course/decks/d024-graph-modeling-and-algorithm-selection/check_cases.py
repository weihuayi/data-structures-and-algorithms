"""Independent finite references + generated prototype SVG contract checks."""
from pathlib import Path
from itertools import combinations
from html.parser import HTMLParser
import re
import xml.etree.ElementTree as ET
from case_model import V,E,K,N,NE,H,R1,R2,bfs,dfs,rounds,kruskal,paths,spanning_trees

def run():
    ds,ps=rounds('dijkstra'),rounds('prim')
    assert ds[2]==dict(used=('S','B'),val=(0,6,2,4,None),parent=(None,'S','S','B',None))
    assert ps[2]==dict(used=('S','B'),val=(0,6,2,2,None),parent=(None,'S','S','B',None))
    assert ds[3]==dict(used=('S','B','C'),val=(0,6,2,4,6),parent=(None,'S','S','B','C'))
    assert ps[3]==dict(used=('S','B','C'),val=(0,3,2,2,2),parent=(None,'C','S','B','C'))
    assert ds[4]['used'][-1]=='A' and ps[4]['used'][-1]=='T'
    # Equal edge weights do not imply multiple optimal trees (homework vs p23).
    for edges, optimum, count in ((E, 9, 1), (H, 7, 1), (K, 6, 2)):
        costs = [w for _, w in spanning_trees(V, edges)]
        assert (min(costs), costs.count(optimum)) == (optimum, count)
    # Independent path enumeration; final distances and shortest-path tree semantics.
    assert ds[-1]['val']==tuple(min(w for path,w in paths(V,E,'S',v)) for v in V)
    assert min(w for _,w in spanning_trees(V,E))==sum(ps[-1]['val'])==9
    steps=kruskal()
    assert [s['edge'] for s in steps]==[('S','A',1),('A','C',1),('S','B',2),('B','C',2),('C','T',2)]
    assert [s['accepted'] for s in steps]==[True,True,True,False,True]
    assert steps[2]['groups']==steps[3]['groups']==(('S','A','B','C'),('T',))
    assert steps[2]['selected']==steps[3]['selected'] and steps[2]['total']==steps[3]['total']==4
    assert steps[4]['groups']==(V,) and steps[4]['total']==min(w for _,w in spanning_trees(V,K))==6
    routes=paths(N,NE,'P','U')
    assert min(len(path)-1 for path,_ in routes)==2
    assert {path for path,w in routes if len(path)==3}=={('P','Q','U'),('P','R','U')}
    assert min(w for _,w in routes)==4
    assert [(path,w) for path,w in routes if w==4]==[(('P','R','Q','U'),4)]
    assert min(w for _,w in spanning_trees(N,NE))==4
    assert [(es,w) for es,w in spanning_trees(N,NE) if w==4]==[((('Q','U',1),('P','R',2),('Q','R',1)),4)]
    print('PASS: p19 input/update/tie/parent/final objectives; p23 ordering/group invariants/stop/minimum; p28 both paths/MST exhaustive references')
    html=Path(__file__).with_name('index.html').read_text()
    def section(id):
        return re.search(r'<section\b[^>]*data-page-id="'+id+r'"[^>]*>.*?</section>',html,re.S).group()
    def svgs(id):return [ET.fromstring(s) for s in re.findall(r'<svg\b.*?</svg>',section(id),re.S)]
    def graph_spec(svg):
        edges={}
        for g in svg.findall('g'):
            if 'data-edge' in g.attrib:
                edges[g.get('data-edge')]=(int(g.find('text').text),g.find('path').get('class'))
        return edges
    def verify(svg,vertices,edges):
        assert {g.get('data-vertex') for g in svg.findall('g') if g.get('data-vertex')}==set(vertices)
        spec=graph_spec(svg)
        assert {edge:w for edge,(w,cls) in spec.items()}=={f'{a}-{b}':w for a,b,w in edges}
        return spec
    (p19,)=svgs('compare-key-update'); verify(p19,V,E)
    p23=svgs('kruskal-reject'); assert len(p23)==3
    specs=[verify(s,V,K) for s in p23]
    assert 'candidate' in specs[0]['B-C'][1] and 'rejected' in specs[1]['B-C'][1]
    for i,state in enumerate([steps[2],steps[3],steps[4]]):
        assert {key for key,(w,cls) in specs[i].items() if 'marked' in cls.split()}=={f'{a}-{b}' for a,b,w in state['selected']}
    (p28,)=svgs('transfer'); verify(p28,N,NE)
    for id in ('compare-key-update','kruskal-reject','transfer'):
        s=section(id)
        assert 'data-task-input' in s and 'data-task-prompt' in s and 'data-task-answer' in s
        assert not re.search(r'<details\b[^>]*\bopen\b',s)
        assert s.count('data-required-context')>=2
    assert section('kruskal-reject').count('tree-step-panel')==2
    assert section('kruskal-reject').count('tree-step-panel" hidden')==1
    print('PASS: five CP2 SVGs, weighted-edge data, marked/rejected states and collapsed task contracts')
    graph_pages={'road-model':(E,), 'model-conditions':(E,), 'goal-diagnosis':(E,),
                 'graph-representation':(E,), 'dfs-bfs':(E,E), 'bfs-layer':(E,),
                 'distance-state':(E,), 'dijkstra-update':(E,), 'closure-predict':(R1,),
                 'search-boundaries':(R2,), 'network-cost':(E,), 'spt-versus-mst':(E,E),
                 'prim-cut-key':(E,), 'compare-traces':(E,), 'why-safe':(E,),
                 'kruskal-components':(E,)*4, 'operation-cost':(E,), 'c11-predict-run':(E,)}
    for id,edge_sets in graph_pages.items():
        graphs=svgs(id);assert len(graphs)==len(edge_sets),(id,len(graphs))
        for svg,edges in zip(graphs,edge_sets):verify(svg,V,edges)
    def marked(svg,cls='marked'):
        return {frozenset(k.split('-')) for k,(_,c) in graph_spec(svg).items() if cls in c.split()}
    for svg,parents in zip(svgs('dfs-bfs'),[dfs(V,E)[1],bfs(V,E)[2]]):
        assert marked(svg)=={frozenset((u,v)) for u,v in zip(parents,V) if u is not None}
    for svg,state in zip(svgs('spt-versus-mst'),[ds[-1],ps[-1]]):
        assert marked(svg)=={frozenset((u,v)) for u,v in zip(state['parent'],V) if u is not None}
    for svg,state in zip(svgs('kruskal-components'),kruskal(E)):
        assert marked(svg)=={frozenset((u,v)) for u,v,w in state['selected']}
    assert marked(svgs('prim-cut-key')[0],'candidate')=={frozenset('SA'),frozenset('BC')}
    assert marked(svgs('why-safe')[0],'candidate')=={frozenset('SA'),frozenset('AC'),frozenset('CT')}
    for id in ('goal-diagnosis','bfs-layer','dijkstra-update','closure-predict','c11-predict-run'):
        t=section(id);assert all(x in t for x in ['data-task-input','data-task-prompt','data-task-answer','data-required-context'])
        assert not re.search(r'<details\b[^>]*\bopen\b',t)
    assert len(re.findall(r'<section\b[^>]*data-page-id=',html))==30
    print(f'PASS: all {5+sum(len(x) for x in graph_pages.values())} generated network SVGs match declared inputs; DFS/BFS trees, SPT/MST, Kruskal forest, cross-cut candidates, eight collapsed tasks and 30 IDs')
if __name__=='__main__':run()
