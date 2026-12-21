"""D024 teaching inputs and deterministic Python state generators; C11 demo is independent."""
from itertools import combinations

V = tuple("SABCT")
E = (("S","A",6),("A","T",4),("S","B",2),("B","C",2),("C","T",2),("A","C",3))
K = tuple((a,b,1 if (a,b) in {("S","A"),("A","C")} else w) for a,b,w in E)
H = tuple((a,b,1 if (a,b)==("S","A") else w) for a,b,w in E)
R1 = tuple(e for e in E if e[:2] != ("B","C"))
R2 = tuple(e for e in E if "T" not in e[:2])
N = tuple("PQRU")
NE = (("P","Q",5),("Q","U",1),("P","R",2),("Q","R",1),("R","U",5))

def rounds(mode):
    """Snapshots AFTER all neighbor updates, plus initial state."""
    assert mode in ('dijkstra','prim')
    val=[0]+[None]*(len(V)-1)
    parent=[None]*len(V); used=[]
    def snapshot():
        return dict(used=tuple(used),val=tuple(val),parent=tuple(parent))
    history=[snapshot()]
    for _ in V:
        i=min((i for i in range(len(V)) if V[i] not in used and val[i] is not None),key=lambda i:(val[i],i))
        u=V[i]; used.append(u)
        for a,b,w in E:
            v=b if a==u else a if b==u else None
            if v is None or v in used: continue
            j=V.index(v); c=val[i]+w if mode=='dijkstra' else w
            if val[j] is None or c<val[j]:
                val[j]=c;parent[j]=u
        history.append(snapshot())
    return history

def kruskal(edges=K):
    """Stable input-order ties; stop after n-1 accepted edges."""
    groups=[{v} for v in V]; selected=[]; steps=[]
    for a,b,w in sorted(edges,key=lambda e:e[2]):
        g=next(g for g in groups if a in g); h=next(g for g in groups if b in g)
        accepted=g is not h
        if accepted:
            groups.remove(g); groups.remove(h); groups.append(g|h)
            selected.append((a,b,w))
        components=tuple(tuple(v for v in V if v in g) for g in sorted(groups,key=lambda g:min(V.index(v) for v in g)))
        steps.append(dict(edge=(a,b,w),accepted=accepted,selected=tuple(selected),groups=components,total=sum(w for a,b,w in selected)))
        if len(selected)==len(V)-1: break
    return steps

def paths(vertices,edges,start,target):
    """Independent elementary path enumeration for small graph only."""
    def go(u,path,weight):
        if u==target:
            yield (tuple(path),weight);return
        for a,b,w in edges:
            v=b if a==u else a if b==u else None
            if v is not None and v not in path:
                yield from go(v,path+[v],weight+w)
    return tuple(go(start,[start],0))

def spanning_trees(vertices,edges):
    """Independent exhaustive enumeration of candidate n-1 subsets."""
    for es in combinations(edges,len(vertices)-1):
        seen={vertices[0]}
        while True:
            old=set(seen)
            for a,b,_ in es:
                if a in seen or b in seen: seen.update((a,b))
            if old==seen:break
        if len(seen)==len(vertices): yield es,sum(w for a,b,w in es)

def neighbors(vertices,edges,u):
    return sorted([b if a==u else a for a,b,w in edges if u in (a,b)],key=vertices.index)

def bfs(vertices,edges):
    order=[]; q=[vertices[0]]; layer={vertices[0]:0}; parent={vertices[0]:None}
    while q:
        u=q.pop(0);order.append(u)
        for v in neighbors(vertices,edges,u):
            if v not in layer:
                layer[v]=layer[u]+1;parent[v]=u;q.append(v)
    return tuple(order),tuple(layer.get(v) for v in vertices),tuple(parent.get(v) for v in vertices)

def dfs(vertices,edges):
    order=[]; parent={vertices[0]:None}
    def visit(u):
        order.append(u)
        for v in neighbors(vertices,edges,u):
            if v not in parent:
                parent[v]=u;visit(v)
    visit(vertices[0])
    return tuple(order),tuple(parent.get(v) for v in vertices)
