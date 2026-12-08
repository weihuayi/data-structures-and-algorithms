"""Independent teaching-state checks, not a general production AVL library."""
import unittest,sys,re
import xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'tools/deck'))
from build import load_deck
DECK=Path(__file__).resolve().parents[1]
mod=load_deck(DECK)

class Node:
    def __init__(self,key):self.key=key;self.left=None;self.right=None

def ht(x):return 0 if x is None else 1+max(ht(x.left),ht(x.right))
def rotate_left(a):
    b=a.right;a.right=b.left;b.left=a;return b
def rotate_right(a):
    b=a.left;a.left=b.right;b.right=a;return b

def balance(x):
    if ht(x.left)-ht(x.right)>1:
        if ht(x.left.right)>ht(x.left.left):x.left=rotate_left(x.left)
        return rotate_right(x)
    if ht(x.right)-ht(x.left)>1:
        if ht(x.right.left)>ht(x.right.right):x.right=rotate_right(x.right)
        return rotate_left(x)
    return x

def ins(x,key):
    if x is None:return Node(key)
    if key<x.key:x.left=ins(x.left,key)
    else:x.right=ins(x.right,key)
    return balance(x)

def delete(x,key):
    if x is None:raise AssertionError('missing key')
    if key<x.key:x.left=delete(x.left,key)
    elif key>x.key:x.right=delete(x.right,key)
    else:
        if x.left is None:return x.right
        if x.right is None:return x.left
        s=x.right
        while s.left:s=s.left
        x.key=s.key;x.right=delete(x.right,s.key)
    return balance(x)

def inorder(x):return [] if x is None else inorder(x.left)+[x.key]+inorder(x.right)
def edges(x):
    if x is None:return set()
    return {(x.key[1],y.key[1]) for y in (x.left,x.right) if y is not None}|edges(x.left)|edges(x.right)
def invariant(x, low=None, high=None):
    """Strict global BST bounds and AVL balance, not merely parent comparisons."""
    if x is None:
        return True
    if (low is not None and x.key <= low) or (high is not None and x.key >= high):
        return False
    return (abs(ht(x.left)-ht(x.right)) <= 1
            and invariant(x.left, low, x.key)
            and invariant(x.right, x.key, high))

# Fixed teaching input is independent of the slide source and C implementation.
RECORDS = [('E08','09:00'),('E15','13:00'),('E03','10:30'),
           ('E09','16:00'),('E05','14:00'),('E12','13:00')]

def svg_states(body):
    """Read actual SVG text, node centers and directed line endpoints."""
    return [ET.fromstring(x) for x in re.findall(r'<svg\b[^>]*class="tree"[^>]*>.*?</svg>', body, re.S)]

def graph(svg):
    rects = {}
    for rect in svg.findall('rect'):
        x, y, w, h = (float(rect.attrib[k]) for k in ('x','y','width','height'))
        center = (x+w/2, y+h/2)
        if center in rects:
            raise ValueError('duplicate SVG node center')
        rects[center] = {}
    for t in svg.findall('text'):
        kind = t.get('class')
        if kind not in ('nodeid','nodetime'):
            continue
        # D023 tree renderer places ID 2px above center, time 15px below.
        center = (float(t.get('x')), float(t.get('y')) + (2 if kind == 'nodeid' else -15))
        if center not in rects or kind in rects[center]:
            raise ValueError('unmatched or duplicate SVG node label')
        rects[center][kind] = t.text
    nodes, pos = {}, {}
    for center, labels in rects.items():
        if set(labels) != {'nodeid','nodetime'} or labels['nodeid'] in nodes:
            raise ValueError('incomplete or duplicate SVG record')
        i = labels['nodeid']
        nodes[i] = labels['nodetime']
        pos[center] = i
    pairs = []
    for line in svg.findall('line'):
        a = (float(line.get('x1')), float(line.get('y1')))
        b = (float(line.get('x2')), float(line.get('y2')))
        if a not in pos or b not in pos or a[1] >= b[1]:
            raise ValueError('invalid or reversed SVG edge')
        pairs.append((pos[a],pos[b]))
    if len(pairs) != len(set(pairs)):
        raise ValueError('duplicate SVG edge')
    return nodes, set(pairs), {i:center for center,i in pos.items()}

def sequences(body):
    result = []
    for count, cells in re.findall(r'<div class="seq" style="--count:(\d+)">((?:<div><small>.*?</small><b>.*?</b><span>.*?</span></div>)+)</div>', body, re.S):
        rows = re.findall(r'<div><small>(\d+)</small><b>(.*?)</b><span>(.*?)</span></div>', cells)
        if len(rows) != int(count) or [int(i) for i,_,_ in rows] != list(range(int(count))):
            raise ValueError('invalid sequence indices')
        result.append([(i,t) for _,i,t in rows])
    return result

def slots(body):
    groups = re.findall(r'<div class="slots">((?:<div><small>槽 \d+</small><b>.*?</b></div>)+)</div>', body, re.S)
    result = []
    for g in groups:
        rows = re.findall(r'<small>槽 (\d+)</small><b>(.*?)</b>', g)
        if [int(i) for i,_ in rows] != list(range(7)):
            raise ValueError('invalid hash slot numbering')
        result.append([v for _,v in rows])
    return result

def probe(a, target):
    path = []
    for step in range(len(a)):
        p = (int(target[1:])+step)%len(a)
        path.append(p)
        if a[p] == target:
            return p, path
        if a[p] == 'EMPTY':
            break
    return None, path

class Models(unittest.TestCase):
    def test_counts(self):
        ids=[int(i[1:]) for i,_ in mod.records]
        # An inversion contributes exactly one right shift in insertion sort.
        shifts=sum(ids[i]>ids[j] for i in range(len(ids)) for j in range(i+1,len(ids)))
        # Each insertion has one failing key comparison iff some prefix key <= inserted key.
        comparisons=shifts+sum(any(y<=x for y in ids[:i]) for i,x in enumerate(ids) if i)
        self.assertEqual((comparisons,shifts,shifts+len(ids)-1),(11,7,12))
        def path(a,target):
            if not a: return []
            i=(len(a)-1)//2;p=a[i]
            return [p]+([] if target==p else path(a[:i] if target<p else a[i+1:],target))
        self.assertEqual([path(sorted(ids),x) for x in ids],[[8],[8,12,15],[8,3],[8,12,9],[8,3,5],[8,12]])
    def assert_avl_state(self, root, authority, svg):
        self.assertTrue(invariant(root))
        self.assertEqual(inorder(root), sorted((t,i) for i,t in authority.items()))
        nodes, actual_edges, positions = graph(svg)
        self.assertEqual(nodes, authority)
        self.assertEqual(actual_edges, edges(root))
        for a,b in actual_edges:
            if (authority[b],b) < (authority[a],a):
                self.assertLess(positions[b][0], positions[a][0])
            else:
                self.assertGreater(positions[b][0], positions[a][0])

    def test_avl(self):
        self.assertEqual(mod.records, RECORDS)
        authority = dict(RECORDS)
        root = None
        built = {}
        for i in ('E08','E12','E15','E05','E03','E09'):
            root = ins(root,(authority[i],i))
            built[i] = authority[i]
            self.assertTrue(invariant(root))
            self.assertEqual(inorder(root), sorted((t,k) for k,t in built.items()))
        p25, p26, p30 = [svg_states(mod.SLIDES[i-1][1]) for i in (25,26,30)]
        self.assertEqual([len(p25),len(p26),len(p30)],[1,2,2])
        self.assert_avl_state(root,authority,p25[0])
        self.assert_avl_state(root,authority,p26[0])
        self.assertEqual(edges(root),set(mod.e0))
        authority['E07']='11:00'
        root=ins(root,('11:00','E07'))
        self.assert_avl_state(root,authority,p26[1])
        self.assertEqual(edges(root),set(mod.e1))
        root=delete(root,(authority.pop('E03'),'E03'))
        self.assert_avl_state(root,authority,p30[0])
        self.assertEqual(edges(root),set(mod.delete_edges))
        old = authority.pop('E12')
        root=delete(root,(old,'E12'))
        self.assertTrue(invariant(root))
        self.assertEqual(inorder(root), sorted((t,i) for i,t in authority.items()))
        authority['E12']='15:00'
        root=ins(root,('15:00','E12'))
        self.assert_avl_state(root,authority,p30[1])
        self.assertEqual(edges(root),set(mod.modify_edges))
        self.assertEqual(mod.modify_times['E12'],'15:00')

    def test_avl_faults(self):
        # Balanced and locally ordered, but 13 in the left subtree of 12.
        x=Node(12);x.left=Node(8);x.right=Node(16);x.left.right=Node(13)
        self.assertLessEqual(abs(ht(x.left)-ht(x.right)),1)
        self.assertFalse(invariant(x))
        x=Node(12);x.left=Node(8);x.left.left=Node(4)
        self.assertFalse(invariant(x))
        x=Node(12);x.right=Node(12)
        self.assertFalse(invariant(x))

    def test_svg_faults(self):
        svg=svg_states(mod.SLIDES[24][1])[0]
        root=Node(('13:00','E12'))
        for i,t in [('E08','09:00'),('E15','13:00'),('E05','14:00'),('E03','10:30'),('E09','16:00')]:
            root=ins(root,(t,i))
        for label in svg.findall('text'):
            if label.get('class')=='nodetime':
                label.text='00:00'
                break
        with self.assertRaises(AssertionError):
            self.assert_avl_state(root,dict(RECORDS),svg)
        svg=svg_states(mod.SLIDES[24][1])[0]
        line=svg.find('line')
        line.set('x2','-999')
        with self.assertRaises(ValueError):
            graph(svg)

    def test_array_states(self):
        authority=dict(RECORDS)
        expected=[sorted(authority.items(),key=lambda r:(r[1],r[0]))]
        authority['E07']='11:00'
        expected.append(sorted(authority.items(),key=lambda r:(r[1],r[0])))
        del authority['E03']
        expected.append(sorted(authority.items(),key=lambda r:(r[1],r[0])))
        authority['E12']='15:00'
        expected.append(sorted(authority.items(),key=lambda r:(r[1],r[0])))
        self.assertEqual([mod.bytime,mod.inserted,mod.deleted,mod.modified],expected)
        self.assertEqual(sequences(mod.SLIDES[22][1]),expected)

    def test_hash(self):
        a=['EMPTY']*7
        for i,t in RECORDS:
            for step in range(7):
                p=(int(i[1:])+step)%7
                if a[p]=='EMPTY':
                    a[p]=i
                    break
            else:
                self.fail('full')
        authority=dict(RECORDS)
        def check_state(expected):
            live=[x for x in a if x not in ('EMPTY','DELETED')]
            self.assertCountEqual(live,authority.keys())
            for key in authority:
                p,path=probe(a,key)
                self.assertIsNotNone(p)
                self.assertEqual(a[p],key)
                self.assertLessEqual(len(path),7)
            self.assertEqual(a,expected)
        check_state(mod.H)
        a[3]='DELETED';del authority['E03'];check_state(mod.HD)
        self.assertEqual(probe(a,'E09'),(4,[2,3,4]))
        broken=a.copy();broken[3]='EMPTY'
        self.assertIsNone(probe(broken,'E09')[0])
        self.assertIsNone(probe(a,'E03')[0])
        a[0]='E07';authority['E07']='11:00';check_state(mod.HI)
        self.assertEqual(len(probe(a,'E14')[1]),7)
        self.assertIsNone(probe(a,'E14')[0])
        self.assertEqual(slots(mod.SLIDES[26][1]),[mod.H,mod.HD,mod.HI])

    def test_heap(self):
        keys={i:(t,i) for i,t in RECORDS}
        order=['E08','E03','E12','E09','E05','E15']
        expected={(order[(i-1)//2],order[i]) for i in range(1,len(order))}
        self.assertEqual(set(mod.HEAP),set(keys))
        self.assertEqual(set(mod.HE),expected)
        self.assertTrue(all(keys[x]<=keys[y] for x,y in expected))
        for n in (9,28):
            states=svg_states(mod.SLIDES[n-1][1])
            self.assertEqual(len(states),1)
            nodes, pairs, pos=graph(states[0])
            self.assertEqual(nodes,dict(RECORDS))
            self.assertEqual(pairs,expected)
            self.assertEqual(sorted(pos,key=lambda i:(pos[i][1],pos[i][0])),order)

    def test_range(self):
        self.assertEqual(sequences(mod.SLIDES[13][1])[-1], [('E03','10:30'),('E12','13:00'),('E15','13:00')])
        self.assertEqual([i for i,t in mod.bytime if '10:00'<=t<'14:00'],['E03','E12','E15'])
        self.assertEqual([i for i,t in mod.bytime if '13:00'<=t<'14:00'],['E12','E15'])
        self.assertEqual([i for i,t in mod.bytime if '13:00'<=t<'13:00'],[])

if __name__=='__main__':unittest.main()
