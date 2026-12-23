"""D024 full teaching deck; CP2 design baseline. Build with tools/deck/build.py D024."""
from pathlib import Path
import sys
from base64 import b64encode
sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'tools'/'deck'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from components import CourseDeck, Section, task_workspace
from graph_diagram import graph
from tree_trace import player
from case_model import V,E,K,N,NE,H,R1,R2,rounds,kruskal,bfs,dfs
DECK_ID='D024'
TITLE='从关系建模到图算法选择'
MATH=True
COURSE=CourseDeck([
    Section('model','从道路网络到图上的计算问题','需要保留什么关系，要得到什么结果？','道路网络的抽象、计算目标、图的存储表示。'),
    Section('search','图搜索与最短路径','找到一条路，为什么不等于找到最短路？','可达性、搜索层次、距离更新及算法成立条件。'),
    Section('trees','最短路径与最小生成树','两种相似的选择规则，为什么会产生不同的树？','累计路径权值、接入边权、连通分组与安全选择。'),
    Section('choice','图算法的代价与计算方案选择','面对新的任务，怎样选择计算方法？','表示、辅助信息、基本操作及计算结果的核对。')
])
def p(s,cls=''): return f'<p class="{cls}">{s}</p>'
def table(h,rows):
    return '<table class="d24-table"><thead><tr>'+''.join(f'<th scope="col">{x}</th>' for x in h)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'
def panel(title,s): return f'<div class="d24-panel"><h3>{title}</h3>{s}</div>'
def call(s):return f'<div class="d24-call">{s}</div>'
def math(s):return r'\('+s+r'\)'
def fmt(x):return math(r'\infty') if x is None else str(x)
def pred(x):return '—' if x is None else x
def cols(a,b):return '<div class="d24-cols">'+a+b+'</div>'
def lesson(s):return '<div class="d24-lesson">'+s+'</div>'
def add(id,title,body,section,goal,activity='讲述、观察与追问'):
    COURSE.add(id,title,lesson(body),section=section,goal=goal,activity=activity)
def exercise(id,title,inp,q,a,section,goal,activity,withheld=(),layout='columns'):
    COURSE.add(id,title,lesson(task_workspace(inp,q,a,layout=layout)),section=section,role='exercise',goal=goal,activity=activity,withheld_results=withheld)
def support(id,title,body):return f'<details class="d24-support" data-knowledge-support="{id}"><summary>{title}</summary>{body}</details>'
def jump(id,num,label):return f'<a href="#slide-{num}" data-d24-jump="{id}">{label}</a>'
def code_link():
    # The HTML derivative can download the authoritative C bytes even from file://.
    payload=b64encode(Path(__file__).with_name('code').joinpath('graph_demo.c').read_bytes()).decode('ascii')
    return f'<a href="data:text/plain;base64,{payload}" data-source="code/graph_demo.c" download="graph_demo.c">下载 C11 源码</a>' 
def pair(es):return [(a,b) for a,b,_ in es]
def edges_text(es):return '、'.join(f'{a}–{b}（{w}）' for a,b,w in es)
def groups_text(g):return '，'.join('{'+'、'.join(x)+'}' for x in g)
def parent_edges(state):
    return [(parent,v) for v,parent in zip(V,state['parent']) if parent is not None]

def req(s,name):return f'<div data-required-context="{name}">{s}</div>'
pos={'S':(38,110),'A':(174,39),'B':(174,182),'C':(303,110),'T':(425,39)}
labelpos={('S','A'):(100,64),('A','T'):(300,27),('S','B'):(100,166),('B','C'):(247,167),('C','T'):(376,98),('A','C'):(244,99)}
posn={'P':(39,112),'Q':(195,39),'R':(195,181),'U':(351,112)}
labeln={('P','Q'):(108,65),('Q','U'):(282,65),('P','R'):(108,167),('Q','R'):(211,114),('R','U'):(282,167)}
def diagram(edges,caption,**kwargs):
    small=edges==NE
    return graph(posn if small else pos,[(a,b) for a,b,w in edges],
                 labels={(a,b):w for a,b,w in edges},caption=caption,
                 label_positions=labeln if small else labelpos,
                 view_box=(0,0,390,220) if small else (0,0,465,220),**kwargs)

cover='<link rel="stylesheet" href="lesson.css"><script defer src="lesson.js"></script><div class="d24-cover">'+p('同一个关系网络，为什么不同的计算目标需要不同的算法？','d24-cover-lead')+'<div class="d24-cover-line"><strong>核心主线</strong><div>关系模型 → 计算目标 → 信息组织 → 算法机制 → 方案选择</div></div>'+p('D024 · 数据结构与算法 · 综合复习与计算实践','d24-meta')+'</div>'
COURSE.add('cover',TITLE,lesson(cover),role='cover',goal='建立本讲主问题')
COURSE.outline('outline','面对关系网络，怎样选择合适的算法？')
COURSE.start_section('model')
# 4–7: object, conditions, distinct goals, representation.
numbers=p('编号：S=0，A=1，B=2，C=3，T=4。','d24-compact')
road=diagram(E,'教学假设：固定双向道路，边权为通行时间（分钟）。')
edge_table=table(['道路']+[a+'–'+b for a,b,w in E],[['时间（分钟）']+[w for a,b,w in E]])
add('road-model','怎样把配送道路变成计算对象？',
    cols(road,'<div>'+panel('顶点与边',p('S 为配送起点，T 为配送目标，A、B、C 为中间地点；无向边表示两地互通。')+numbers)+panel('权值与假设',p('每条道路的时间固定、非负；示意图的位置不表示距离或时间。'))+'</div>')+edge_table+
    call('用顶点集合、边集合和边权描述道路网络：'+math(r'G=(V,E),\;w:E\to\mathbb{R}_{\ge 0}')+'。'),
    'model','建立现实对象与图的对应')
add('model-conditions','道路关闭和通行时间改变，模型哪里变了？',
    cols(road,'<div>'+panel('道路 B–C 双向关闭',p('删除无向边 B–C；其余道路与时间不变。'))+panel('道路 S–A 通行时间变为 1 分钟',p('边仍在，只更新其权值。'))+'</div>')+
    call('边存在、方向、权值各自独立；无边不等于 0 权。口头判断：若 A→T 只准单向通行，应改方向还是权值？'),
    'model','区分关系存在、方向和权值')
exercise('goal-diagnosis','能到达、道路最少、用时最短，是同一个问题吗？',
    req(road,'完整道路图')+numbers,p('<b>独立作答 · 2 分钟</b>')+p('从 S 到 T，分别说明“能到达”“道路最少”“用时最短”要求什么；写出候选路径及对应指标。'),
    table(['目标','核对结果与理由'],[
        ('可达','例如 S–A–T；存在至少一条通路。'),
        ('最少道路数','S–A–T，2 条（10 分钟）；没有直接道路 S–T。'),
        ('最短时间','S–B–C–T，'+math('2+2+2=6')+' 分钟；其余简单路径时间更大。')])+
    p('最少道路数与最短时间的目标不同，后续分别研究如何计算。','d24-meta'),
    'model','诊断三类目标','独立2分钟；反馈1.5分钟',('S–A–T，2 条','S–B–C–T，'))
add('graph-representation','同一张图怎样存储，才能支持计算？',
    cols('<div>'+road+numbers+'</div>','<div>'+panel('邻接矩阵：A 行',table(['编号','0','1','2','3','4'],[['A','6','−1','−1','3','4']])+p('−1 表示无直接边（含本例无自环）；0 权仍是合法的边。','d24-meta'))+
    panel('邻接表：A 的邻接项',p('(S, 6) → (C, 3) → (T, 4)')+p('按编号升序枚举；每项存邻居及边权。','d24-meta'))+'</div>')+
    call('枚举 A 的邻居：矩阵检查 5 个位置；邻接表访问 3 项。图的关系本身没有改变。'),
    'model','区分图对象与存储方式')

COURSE.start_section('search')
# 9–14: search states, distance relaxation and boundaries.
def tree_pairs(par):return [(u,v) for u,v in zip(par,V) if u is not None]
bo,bh,bp=bfs(V,E); do,dp=dfs(V,E)
add('dfs-bfs','怎样在有环的路网中寻找可达地点？',
    p('从 S 开始，邻居按编号升序；发现时做标记，避免重复进入。'+ '编号 S=0，A=1，B=2，C=3，T=4。','d24-compact')+
    cols(panel('深度优先搜索（Depth-First Search, DFS）',
               diagram(E,'搜索树：红粗线。',marked=tree_pairs(dp),legend='')+
               p('递归（或显式栈模拟递归）：沿一支深入；访问 '+ ' → '.join(do)+'。')),
         panel('广度优先搜索（Breadth-First Search, BFS）',
               diagram(E,'搜索树：红粗线。',marked=tree_pairs(bp),legend='')+
               p('先入先出（First In, First Out, FIFO）队列：出队 '+' → '.join(bo)+'。')))+
    call('两者都能发现可达地点；DFS 找到的路径不保证道路数最少。'),
    'search','比较搜索机制、搜索树与访问次序')
exercise('bfs-layer','为什么按层次搜索能得到最少道路数？',
    req(diagram(E,'处理完 S，A 与 B 已发现。',states={'S':'visited','A':'examined','B':'examined'}),'完整道路图')+
    req(table(['顶点']+list(V),[['层次 '+math('h'),'0','1','1','—','—'],['前驱','—','S','S','—','—']])+p('队列（队首在左）：A，B。','d24-compact'),'当前层次与队列'),
    p('邻居按编号升序；发现即标记，首次写入前驱。')+call('处理队首 A 后，队列、C 和 T 的层次与前驱怎样改变？'),
    table(['队列','C 的层次/前驱','T 的层次/前驱'],[['B，C，T','2 / A','2 / A']])+
    p('由前驱 T←A←S 逆向恢复 S–A–T。所有层次较小的顶点先于更深层处理，因此首次发现的层次就是最少边数。'),
    'search','从 FIFO 与发现标记理解最少边数','短预测与反馈4分钟',('B，C，T','2 / A'),layout='columns')
add('distance-state','道路通行时间不全相同时，需要维护什么？',
    cols(diagram(E,'红粗线：当前已知路径 S–B–C。',marked=[('S','B'),('B','C')],legend=''),
         '<div>'+panel('从边数到累计距离',p('经过 S–B–C 的时间为 '+math('2+2=4')+' 分钟。')+
         p('暂定距离 '+math('d[C]=4')+'：目前已知到 C 的最短路径的长度，不一定已最终确定。'))+
         panel('辅助状态',p(math('d[v]')+'：已知路径的最小累计权值，未知为 '+math(r'\infty')+'。')+
         p('前驱用于恢复路径；已确认集合 '+math('U')+' 保存最终距离已确定的顶点。'))+'</div>')+
    call('Dijkstra：从未确认顶点中选择暂定距离最小者，再利用其出边改进其他距离。'),
    'search','建立暂定距离、前驱、确认集合的角色')
d=rounds('dijkstra');k=rounds('prim')
exercise('dijkstra-update','怎样利用新确认顶点改进路径？',
    req(diagram(E,'回到刚处理完 S 的时刻，本轮选 B。',states={'S':'visited','B':'current'}),'完整道路图')+
    req(table(['顶点']+list(V),[['暂定距离']+[fmt(v) for v in d[1]['val']],['前驱']+[pred(v) for v in d[1]['parent']]])+
    p(r'已确认 \(U=\{S\}\)；\(d[B]=2\)。','d24-compact'),'处理 B 前的状态'),
    p(r'依次比较尚未确认邻居的候选距离 \(d[B]+w(B,v)\)，严格改善才更新距离和前驱。')+
    p('边权非负，同值选小编号（S、A、B、C、T 依次为 0–4）。')+
    call('预测 C 在处理 B 后的暂定距离和前驱。此时 C 已确认吗？为什么？'),
    p(r'\(2+2=4<\infty\)，故 \(d[C]=4\)，前驱 B。')+
    p(r'本轮只确认 B，\(U=\{S,B\}\)。C 的暂定距离虽已最小，要等下一轮被选中才确认。')+
    p('全部确认顺序：S → B → C → A → T。')+
    table(['顶点']+list(V),[['最终距离（分钟）']+[fmt(v) for v in d[-1]['val']],['前驱']+[pred(v) for v in d[-1]['parent']]])+
    p('只求 S 到 T 时，确认 T 即可停止。本例求单源最短路径，列出从 S 到所有可达顶点的最短距离。','d24-meta'),
    'search','区分暂定距离的更新与顶点的确认','短预测与反馈4分钟',('前驱 B。','全部确认顺序'))
exercise('closure-predict','关闭 B–C 后，两种最优结果怎样变化？',
    req(diagram(R1,'B–C 已双向关闭，其余道路及时间不变。'),'关闭后的完整路网')+
    req(p('原图：最少道路数 2（S–A–T）；最短时间 6 分钟（S–B–C–T）。','d24-compact'),'原图结果与对照条件'),
    p('<b>独立作答 · 3 分钟</b>')+p('分别求 S→T 的最少道路数、最短时间及相应路径。哪一个最优值发生变化？为什么？'),
    table(['目标','关闭后','与原图比较'],[['最少道路数','S–A–T，2 条','不变'],['最短时间','S–A–T，10 分钟','增加 4 分钟']])+
    p('原最短时间路径依赖 B–C；原最少边数路径不依赖该边。删除边移除了部分候选路径，两个目标受影响不同。'),
    'search','通过删除边检验目标独立性','独立3分钟；反馈1分钟',('增加 4 分钟','S–A–T，10 分钟'))
add('search-boundaries','哪些条件决定算法是否适用？',
    cols(diagram(R2,'独立变式：关闭 A–T、C–T；T 孤立。'),
         '<div>'+panel('不可达不是 0',p(r'S 到 T 不可达：无路径、无前驱，距离 \(\infty\)。BFS 的可达集合也不含 T。'))+
         panel('边权假设',p('所有边同一正权：最少边数等价于最短累计权值。')+p('Dijkstra 的确认规则要求非负权；有负权需另选算法。'))+'</div>')+
    p('本例是无向道路图，不用负权道路模拟真实通行时间。','d24-meta'),
    'search','回收不可达、等权、非负权的边界')

COURSE.start_section('trees')
# 16–18: independent construction model, tree objective and crossing edge.
add('network-cost','如果要建设连接所有地点的网络，目标发生了什么变化？',
    cols('<div>'+diagram(E,'独立通信建设假设：边权表示建设成本（统一成本单位）。')+numbers+'</div>',
         '<div>'+panel('任务',p('在候选连接中选取一组边，连接全部五个地点，使所选边成本之和最小。'))+
         panel('约束与输出',p('无向、连通；输出 4 条树边及总成本。不连通时不存在全图生成树。')+
         p('即最小生成树（Minimum Spanning Tree, MST）。'))+'</div>')+
    call('复用同一数学图的数值，但成本不是时间；目标从单源路径变成全网连接。'),
    'trees','明确独立建设模型及最小生成树目标')
spt=parent_edges(d[-1]);mst=parent_edges(k[-1])
add('spt-versus-mst','两棵树都连接全部顶点，它们分别保证什么？',
    p('对相同的带权数学图比较两个优化目标（以数值权为单位）。','d24-compact')+
    cols(panel('最短路径树（根 S）',diagram(E,'红粗线：最短路径树边。',marked=spt,legend='')+
               p(r'S 到 A 的树中路径：S–A，权和 6。')+p(r'树边总权：\(6+2+2+2=12\)。')),
         panel('最小生成树',diagram(E,'红粗线：最小生成树边。',marked=mst,legend='')+
               p(r'S 到 A 的树中路径：S–B–C–A，权和 7。')+p(r'树边总权：\(2+2+2+3=9\)。')))+
    call('最短路径树保证每个根到顶点的距离最小；最小生成树保证所有树边总权最小。'),
    'trees','区分单源距离与全树总权两种输出契约')
add('prim-cut-key','怎样用最低代价把新地点接入当前树？',
    cols(diagram(E,'红粗线：已选 S–B；橙虚线：跨割候选 S–A、B–C。',marked=[('S','B')],candidate=[('S','A'),('B','C')],states={'S':'visited','B':'visited'},legend=''),
         '<div>'+p(r'当前树顶点 \(U=\{S,B\}\)，外部为 A、C、T。')+
         table(['外部顶点','接入边','最小接入成本'],[['A','S–A','6'],['C','B–C','2'],['T','无',math(r'\infty')]])+
         p(r'\(\mathrm{key}[v]=\min_{u\in U,\;uv\in E}w(u,v)\)：从当前树接入外部顶点 \(v\) 的单边最小成本。','d24-compact')+'</div>')+
    call('选接入边 B–C，纳入 C；用 C 的边重新比较候选。根的 0 是初始化约定，不是一条边。'),
    'trees','建立当前割、接入边权、选边和更新的联系')


# 19: compare local updates before the full trajectories on p20.
d=rounds('dijkstra'); k=rounds('prim')
assert d[2]['used']==k[2]['used']==('S','B')
def state_table(ds,ks):
    return table(['顶点']+list(V),[
        ['编号']+list(range(5)),
        [math('d')+'（分钟）']+[fmt(x) for x in ds['val']],
        ['Dijkstra 前驱']+[pred(x) for x in ds['parent']],
        [math(r'\mathrm{key}')+'（成本）']+[fmt(x) for x in ks['val']],
        ['Prim 前驱']+[pred(x) for x in ks['parent']]])
initial=cols(req(diagram(E,'同一数学图：道路时间（分钟）／建设成本（单位）。',states={'S':'visited','B':'visited','C':'current'}),'完整边及权值'),
    req(p(r'处理 B 后：\(U=\{S,B\}\)，本轮均选择 C。','d24-compact')+state_table(d[2],k[2]),'完整更新前状态、编号及前驱'))
rules='<div class="d24-rule-strip">'+p(r'<b>Dijkstra</b> 累计距离：\(d[C]+w(C,v)\)')+p(r'<b>Prim</b> 接入边权：\(w(C,v)\)')+'</div>'
q19=p('独立作答 · 4 分钟：处理 C 后，A、T 的候选值、更新与前驱？下轮各选谁？为什么？')+p(r'严格改善才更新；同值取小编号。\(U\)：已确认／已纳入；已确认 \(d\)：最终距离；已纳入 \(\mathrm{key}\)：历史接入边权（根约定为 0）；\(\infty\)：暂无候选。','d24-meta')
a19=table(['待更新顶点','Dijkstra：累计距离（分钟）','Prim：接入边权（成本单位）'],[
    ('A',math('4+3=7')+'；保留 6，前驱 S', '3；更新为 3，前驱 C'),
    ('T',math('4+2=6')+'；更新为 6，前驱 C','2；更新为 2，前驱 C')])+call('下轮 Dijkstra 选 A（A、T 同为 6，编号较小）；Prim 选 T（接入成本 2 小于 A 的 3）。')+p('Dijkstra 比较另一条到目标的累计路径；Prim 比较从当前树进入目标的一条边。','d24-meta')
COURSE.add('compare-key-update','处理 C 时，两种算法怎样更新？',lesson(task_workspace(initial+req(rules,'两个候选计算规则'),q19,a19,layout='stacked')),section='trees',role='exercise',goal='独立推演两个算法的局部状态更新',activity='独立4分钟；反馈2分钟',withheld_results=('下轮 Dijkstra 选 A','更新为 3，前驱 C'))

# 20–22: synchronized whole rounds, proof boundaries, Kruskal in the original graph.
def round_panel(i):
    ds,ks=d[i],k[i]
    chosen=lambda st:st['used'][-1] if i else '—'
    have=lambda st:'、'.join(st['used']) or '—'
    return (p('初始状态' if i==0 else f'第 {i} 轮邻居更新完成'+('（全部完成）' if i==5 else ''),'d24-state-title')+
        p(f'Dijkstra 选 {chosen(ds)}；已确认：{have(ds)}。','d24-compact')+
        p(f'Prim 选 {chosen(ks)}；已纳入：{have(ks)}。','d24-compact')+
        table(['状态']+list(V),[
         [math('d')+'（分钟）']+[fmt(x) for x in ds['val']],['Dijkstra 前驱']+[pred(x) for x in ds['parent']],
         [math(r'\mathrm{key}')+'（成本）']+[fmt(x) for x in ks['val']],['Prim 前驱']+[pred(x) for x in ks['parent']]]))
add('compare-traces','相似的计算结构为什么产生不同的树？',
    cols('<div>'+diagram(E,'共用数学图；编号 S、A、B、C、T 为 0–4。')+
         p('处理 C 后，下轮选点首次分歧。')+
         p('Dijkstra：S → B → C → A → T。')+p('Prim：S → B → C → T → A。')+'</div>',
         '<div>'+player([round_panel(i) for i in range(6)],'同步完整轮次')+
         p(r'已确认的 \(d\) 是最终距离；已纳入的 \(\mathrm{key}\) 是历史接入边权（根 0 为约定）。','d24-meta')+'</div>')+
    call('候选语义不同；树边总权分别为 12、9，不是各点距离之和。'),
    'trees','从局部更新理解不同选择序列与树','关键状态3分钟；其余回看按需')
add('why-safe','两种“最小选择”为什么分别正确？',
    cols(diagram(E,'已确认／已纳入 S、B、C；橙虚线为跨割边 S–A、C–A、C–T。',candidate=[('S','A'),('A','C'),('C','T')],states={'S':'visited','B':'visited','C':'visited'},legend=''),
         '<div>'+panel('Dijkstra：路径前缀',p(r'选未确认的最小 \(d[u]\)（例：A，6）。若有更短路径，第一次越出已确认集 \(U\) 时就产生更小候选，与最小选择矛盾；依赖非负权。'))+
         panel('Prim：安全边交换',p('最轻跨割边 C–T（2）。若相容 MST 未选它，可加入成环、换出另一条跨割边，总权不增。'))+'</div>')+
    support('safe-choice-proof','按需理解：为什么上述推理成立？',
        p(r'<b>Dijkstra：</b>假设存在从源到 \(u\) 的更短路径 \(P\)，\(x\to y\) 是它首次离开已确认集 \(U\) 的边。\(x\) 的距离已正确，处理它时已比较 \(d[x]+w(x,y)\)。由非负权，\(d[y]\le d[x]+w(x,y)\le w(P)&lt;d[u]\)，但 \(y\notin U\)，矛盾。源点距离 0 首先正确。')+
        p(r'<b>Prim：</b>取含全部已选边的一棵 MST。若不含最轻跨割边 \(e\)，加入 \(e\) 形成环；环必含另一条跨割边 \(f\)，它不是已选边。删 \(f\) 后仍是生成树，且 \(w(e)\le w(f)\)，总权不增，故仍为 MST 并含新选边。')+
        p('Prim 割性质不要求非负权；本讲程序为共享非负权输入。','d24-meta')),
    'trees','区别路径前缀论证和安全割性质','解释与追问4分钟')
base_steps=kruskal(E)
def base_k_panel(st):
    a,b,w=st['edge']
    return '<div class="d24-kstate">'+cols(diagram(E,'红粗线：当前已选森林。',marked=pair(st['selected']),legend=''),
                '<div>'+p(f'接受 {a}–{b}（{w}）','d24-state-title')+p('当前分组：'+groups_text(st['groups']))+
                p('已选边：'+edges_text(st['selected']))+call('总成本 '+str(st['total'])+('；四条边连接全部顶点，结束。' if len(st['selected'])==4 else '。'))+'</div>')+'</div>'
add('kruskal-components','不从某个源点出发，也能构造最小生成树吗？',
    p('Kruskal：边按成本升序（同值按输入序）；初始五个单点分组，最轻跨组边为当前分组割上的安全边。','d24-compact')+
    table(['候选顺序']+list(range(1,7)),[['边（成本）']+[a+'–'+b+'（'+str(w)+'）' for a,b,w in sorted(E,key=lambda x:x[2])]])+
    player([base_k_panel(st) for st in base_steps],'Kruskal 原图连通分组')+
    p('并查集（Disjoint Set Union, DSU）维护已选森林（非原图）的分组；find 比代表元（非直接比 parent），union 合并。','d24-meta'),
    'trees','联系排序、森林、连通分组与同一优化目标')

# Candidate p23: after three safe edges, examine B-C; answer is deliberately hidden.
steps=kruskal(); prior=steps[2]; reject=steps[3]; final=steps[4]
k_input=req(diagram(K,'红粗线：前三条已选边；橙虚线：本次待检查边。',marked=pair(prior['selected']),candidate=[('B','C')],legend=''),'变式建设网络、当前森林及待检查边')+req(p('变式：SA、AC 建设成本均改为 1；其他不变。均为统一成本单位。','d24-compact'),'权值变式条件')
ordered=sorted(K,key=lambda e:e[2])
k_prompt=p('按下表顺序检查（成本递增，同值按原输入顺序）；前三条已接受。')+table(['顺序','1','2','3','4','5','6'],[['边']+[f'{a}–{b}' for a,b,w in ordered],['成本']+[str(w) for a,b,w in ordered]])+call('现在检查 B–C：是否接受？请说明理由。')+p('连通分组由当前已选边决定；预测后再核对。','d24-meta')
def k_panel(s):
    is_final=s is final
    a,b,w=s['edge']
    return '<div class="d24-kstate">'+cols(diagram(K,'红粗线：已接受；灰虚线：被拒绝的候选边（并未删除原边）。',marked=pair(s['selected']),rejected=[('B','C')],legend=''),
      '<div>'+p(('接受' if s['accepted'] else '拒绝')+f' {a}–{b}（{w}）','d24-state-title')+p('当前分组：'+groups_text(s['groups']))+p('已选边：'+edges_text(s['selected']))+call('已选总成本 '+str(s['total'])+('；四条边连接全部五点，结束。' if is_final else '；分组和已选森林均不变。'))+'</div>')+'</div>'
k_answer=p('B、C 已由已选边连通（B–S–A–C），加入 B–C 会形成环；因此拒绝。')+player([k_panel(reject),k_panel(final)],'Kruskal 拒绝与完成')+p('按权排序且分组只合并，下一条跨组边是该分组割的最轻候选，故安全。拒绝环边只保证合法性，不单独保证最优。','d24-meta')
COURSE.add('kruskal-reject','检查 B–C 时，Kruskal 应怎样判断？',lesson(task_workspace(k_input,k_prompt,k_answer)),section='trees',role='exercise',goal='解释拒绝边、分组不变及停止条件',activity='短预测与反馈2分钟',withheld_results=('因此拒绝','四条边连接全部五点，结束。'))

COURSE.start_section('choice')
add('operation-cost','哪些基本操作决定图算法的工作量？',
    cols(diagram(E,'五个顶点，六条无向边。'),
         '<div>'+panel('枚举邻居（全图完整访问）',p(r'\(n=5,m=6\)。矩阵逐行扫描 \(5\times5=25\) 个位置。')+
         p(r'邻接表：每条无向边有两项，\(2m=12\) 项。'))+
         panel('选择未处理的最小候选',p(r'朴素数组每轮扫 \(5\) 个槽位，5 轮共 \(25\) 个槽位（不同于邻居扫描）。'))+'</div>')+
    call('Kruskal 还需排序和查询/合并分组。工作量是按明确操作口径计数，不是运行时间。'),
    'choice','分开邻居扫描、最小候选扫描及合并代价')
add('complexity-conditions','换一种图表示，算法就一定更快吗？',
    p(r'设 \(n=|V|,\,m=|E|\)。下表为完整运行的时间上界，依赖具体表示及辅助结构。','d24-compact')+
    table(['算法与具体实现','时间上界','关键工作'],[
         ['DFS / BFS：矩阵',math('O(n^2)'),'扫描矩阵'],
         ['DFS / BFS：邻接表',math('O(n+m)'),'枚举实际邻接项'],
         ['Dijkstra / Prim：矩阵＋数组',math('O(n^2)'),'候选扫描＋矩阵扫描'],
         ['Dijkstra / Prim：邻接表＋数组',math('O(n^2+m)'),'仍逐轮扫描数组选最小'],
         ['Dijkstra / Prim：邻接表＋索引二叉堆',math(r'O((n+m)\log n)'),'堆更新和取最小'],
         ['Kruskal：归并排序＋优化并查集',math(r'O(n+m\log m+m\alpha(n))'),'排序、按秩合并与路径压缩']])+
    p(r'空间：矩阵 \(O(n^2)\)，邻接表 \(O(n+m)\)。本例只换邻接表，邻居扫描从 25 个位置减为 12 项，选最小仍扫 25 个槽位。','d24-compact')+
    support('complexity-why','按需理解：这些量级如何得到？',
        p(r'无向图完整访问 \(2m\) 个邻接项。用数组选最小，至多 \(n\) 轮，每轮扫 \(n\) 个槽位。换用索引堆，至多取最小 \(n\) 次、降低键值 \(O(m)\) 次。')+
        p(r'归并排序最坏 \(O(m\log m)\)。并查集按秩合并并做路径压缩，操作的摊还代价为 \(O(\alpha(n))\)，其中 \(\alpha\) 为增长极慢的反阿克曼函数。连通非平凡图上 Kruskal 可简写为 \(O(m\log m)\)。')+
        p(r'\(O\) 表示渐近上界，\(\Omega\) 下界，\(\Theta\) 紧确量级；不把 \(O\) 当作最坏情况的同义词。多点对查询还有 Floyd 等方法，按需求选择。')),
    'choice','基于实现条件理解算法代价','关键比较2分钟；推导按需')
exercise('c11-predict-run','让程序复现刚才的计算结果',
    req(diagram(E,'数学图：两种独立模型分别解释为道路时间和建设成本。')+numbers,'原始图及编号'),
    p('先预测 S→T 的最少道路数、最短时间及两条路径；再预测最小生成树边集与总成本。')+
    p(code_link()+'。将源码放入自己的目录中的 code/ 子目录，再从其父目录执行（或使用等效 C11 IDE）：','d24-compact')+
    '<pre><code>gcc -std=c11 -Wall -Wextra '+chr(92)+'\n  code/graph_demo.c -o graph_demo\n./graph_demo base</code></pre>'+
    p(r'邻接矩阵下，BFS 用队列，Dijkstra 和 Prim 用数组扫描。Kruskal 用优化并查集和稳定插入排序，排序最坏为 \(O(m^2)\)。','d24-meta'),
    table(['计算','预期输出（base）'],[['BFS','S–A–T；2 条道路'],['Dijkstra','S–B–C–T；6 分钟'],['Prim','SB、BC、CT、AC；总成本 9'],['Kruskal','SB、BC、CT、AC；总成本 9']])+
    p('核对程序输出的路径、目标值、边集；若不一致，检查输入、计算目标、并列规则和实现。','d24-meta'),
    'choice','从预测到真实运行核对','课堂演示2.5分钟',('S–A–T；2 条道路','总成本 9'))
# Candidate p28: independent scenario (not homework H).
n_input=req(diagram(NE,'双向连接固定。边权按任务表示时间（分钟）或建设成本。'),'迁移图完整边和权值')+req(p('编号：P=0、Q=1、R=2、U=3；邻接枚举按编号升序。边权非负。','d24-compact'),'编号及并列规则')
n_prompt=p('<b>独立作答 · 5 分钟</b>')+p('<b>道路：</b>从 P 到 U，求最少道路数、最短时间及相应路径。各选一种算法，用一句话说明理由。')+p('<b>建设：</b>以最低总成本连通全部地点，是什么问题？选一种算法并说明依据。')+p('<b>表示：</b>大图中每点邻居很少，常需枚举邻居。选什么表示？能省去哪类扫描？')
n_answer=call('先区分目标，再选择支持目标的计算机制。')+table(['计算任务','结果或方法及理由'],[
    ('最少道路数','P–Q–U，2 条道路（P–R–U 同优）；BFS 按边数逐层推进，首次到达 U 时边数最少。'),
    ('最短时间','P–R–Q–U，'+math('2+1+1=4')+' 分钟。边权非负，Dijkstra 可逐次确认最小暂定距离。'),
    ('最低建设成本','最小生成树。Prim 取最轻跨割边，或 Kruskal 取最轻跨分量边，割性质保证安全。'),
    ('表示','邻接表：只枚举实际邻接项，省去整行矩阵扫描。空间 '+math('O(n+m)')+'，矩阵为 '+math('O(n^2)')+'。')])+p(r'拓展核对（非必算）：建设边 PR、RQ、QU，共 \(2+1+1=4\) 成本单位。','d24-meta')
COURSE.add('transfer','面对新的网络，怎样选择计算方法？',lesson(task_workspace(n_input,n_prompt,n_answer)),section='choice',role='exercise',goal='独立选择路径与建树算法、图表示并说明理由',activity='独立5分钟；反馈2分钟',withheld_results=('P–R–Q–U','只枚举实际邻接项'))

# 29–30: synthesize and publish actual homework.
add('summary','从目标到算法选择，需要判断什么？',
    table(['比较关系','计算认识','适用条件'],[
      ['同图异目标','BFS：最少边数；Dijkstra：最小累计权值','等正权时目标等价；Dijkstra 非负权'],
      ['同目标异机制','Prim 从树扩展；Kruskal 从森林合并','无向连通图，割性质保证安全边'],
      ['相似机制异语义','Dijkstra 比累计距离；Prim 比接入边权','状态含义决定更新规则与正确性']])+
    call('先明确目标与输入；选择信息组织和计算机制；检查正确性条件、代价和输出。'),
    'choice','回收三类对比与方案选择主线')
closing=(p('目标决定所需信息；信息组织支持算法机制；结果和代价都需核对。','d24-closure-line')+
    panel('<strong>正式作业 A：教材习题（必做）</strong>',
          p('《数据结构（C语言版）（第3版）》第 6 章选择题（7）、算法设计题（4）。选择题给一句理由（已做可复用并补充实现条件）；算法设计题写明有向邻接表、访问标记、起点搜索、目标判定及不可达结束条件。'))+
    panel('<strong>正式作业 B：计算实践（必做）</strong>',
          p('用 '+jump('road-model',4,'第 4 页原道路图')+'／'+jump('network-cost',16,'第 16 页建设图')+'，仅将 SA 的数值由 6 改为 1（其他不变，两模型分别解释）。base 为课堂基准复核；运行 homework 前独立预测变式的 S→T 最少道路数/路径、最短时间/路径及 MST 边集/总成本。')+
          p(code_link()+'，按 '+jump('c11-predict-run',27,'第 27 页编译命令')+' 在个人电脑分别执行：')+
          '<div class="d24-commands"><code>./graph_demo base</code><code>./graph_demo homework</code></div>'+
          p('提交预测、实测及变化／不变的解释（任选一个候选值或选边说明；Prim/Kruskal 均核对）。改代码才附必要代码与测试说明。'))+
    p('A/B 解答及 3–5 行过程记录提交飞书云文档；命名 学号-姓名-D024；按助教通知提交链接。无需 GitHub 推送。详见 <a href="../../assignments/homework-guide.md">课程作业共同规范</a>。','d24-meta'))
COURSE.add('summary-and-homework','课后作业：用新的输入检验图算法',lesson('<div class="d24-closing">'+closing+'</div>'),role='closing',goal='落实正式A/B作业、证据与提交方式')
SLIDES=COURSE.finalize()
