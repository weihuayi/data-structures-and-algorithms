"""Independent teaching-state checks, not a general production AVL library."""
import unittest,sys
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
def invariant(x):
    if x is None:return True
    return abs(ht(x.left)-ht(x.right))<=1 and invariant(x.left) and invariant(x.right)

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
    def test_avl(self):
        keys={i:(t,i) for i,t in mod.records};root=None
        for i in ('E08','E12','E15','E05','E03','E09'):root=ins(root,keys[i]);self.assertTrue(invariant(root))
        self.assertEqual(edges(root),set(mod.e0))
        root=ins(root,('11:00','E07'));self.assertTrue(invariant(root));self.assertEqual(edges(root),set(mod.e1))
        self.assertEqual([i for t,i in inorder(root)],[i for i,t in mod.inserted])
        root=delete(root,keys['E03']);self.assertTrue(invariant(root))
        self.assertEqual(edges(root),set(mod.delete_edges))
        root=delete(root,keys['E12']);root=ins(root,('15:00','E12'));self.assertTrue(invariant(root))
        self.assertEqual(edges(root),set(mod.modify_edges));self.assertEqual(mod.modify_times['E12'],'15:00')
        self.assertEqual([i for t,i in inorder(root)],[i for i,t in mod.modified])
    def test_hash(self):
        a=['EMPTY']*7
        for i,t in mod.records:
            for step in range(7):
                p=(int(i[1:])+step)%7
                if a[p]=='EMPTY':a[p]=i;break
            else:self.fail('full')
        self.assertEqual(a,mod.H);a[3]='DELETED';self.assertEqual(a,mod.HD)
        path=[]
        for s in range(7):
            p=(9+s)%7;path.append(p)
            if a[p] in ('E09','EMPTY'):break
        self.assertEqual(path,[2,3,4]);a[0]='E07';self.assertEqual(a,mod.HI)
    def test_heap(self):
        keys={i:(t,i) for i,t in mod.records}
        self.assertEqual(set(mod.HEAP),set(keys))
        self.assertTrue(all(keys[x]<=keys[y] for x,y in mod.HE))
        # Explicit complete binary-tree array positions corresponding to rendered geometry.
        order=['E08','E03','E12','E09','E05','E15']
        self.assertEqual(set(mod.HE),{(order[(i-1)//2],order[i]) for i in range(1,len(order))})
    def test_range(self):
        self.assertEqual([i for i,t in mod.bytime if '10:00'<=t<'14:00'],['E03','E12','E15'])
        self.assertEqual([i for i,t in mod.bytime if '13:00'<=t<'14:00'],['E12','E15'])
        self.assertEqual([i for i,t in mod.bytime if '13:00'<=t<'13:00'],[])

if __name__=='__main__':unittest.main()
