"""Construct graph-state MPS sites from reachable parity patterns at each cut."""
import numpy as np
from mps import H,array,contract
from round3 import Register,positive
from planner import toggle,cut_table,layout,local_layout

class GraphRegister:
    drive,reseal=Register.drive,Register.reseal
    def __init__(self,n,order=None,local=False):
        self.n=n
        self.local=local
        self.rank_evaluations=0
        self.order=None if order is None else list(order)
        self.dynamic=order is None
        self.rows=[0]*n
        self.active=set()
        self.frame=set()
        self.sites=[]
        self.events=self.plans=self.rebuilds=self.peak_bond=self.peak_entries=0
        self.replans_changed=0
        self.mantissa,self.exponent=positive(.12)

    def materialize(self):
        if self.order is None:
            self.order=list(range(self.n))
        patterns=[0]
        suffix=(1<<self.n)-1
        sites=[]
        for q in self.order:
            suffix^=1<<q
            branches=(0,1) if q in self.active else (0,)
            neighbors=self.rows[q]&suffix
            new=sorted({(p&suffix)^(b*neighbors) for p in patterns for b in branches})
            idx={v:i for i,v in enumerate(new)}
            a=np.zeros((len(patterns),2,len(new)),complex)
            norm=1/np.sqrt(len(branches))
            for i,p in enumerate(patterns):
                for b in branches:
                    j=idx[(p&suffix)^(b*neighbors)]
                    a[i,b,j]=(-1 if b and p>>q&1 else 1)*norm
            site=array(a)
            sites.append(contract('ij,ajb->aib',H,site) if q in self.frame else site)
            patterns=new
        self.sites=sites
        self.peak_entries=max(self.peak_entries,sum(int(np.prod(a.shape)) for a in sites))
        self.peak_bond=max(self.peak_bond,max(a.shape[-1] for a in sites))
        self.rebuilds+=1

    def gate(self,name,t,c=None):
        if not 0<=t<self.n:
            raise ValueError("invalid target")
        if name=='H' and c is None:
            if t not in self.active:
                self.active.add(t)
            else:
                self.frame.symmetric_difference_update([t])
        elif name=='CX' and c in self.active and t in self.frame and c not in self.frame and c!=t:
            toggle(self.rows,c,t)
            if self.dynamic:
                if self.local:
                    new,count=local_layout(self.rows,self.order)
                else:
                    new,_=layout(cut_table(self.rows),self.n)
                    count=1<<(self.n-1)
                self.rank_evaluations+=count
                self.replans_changed+=int(new!=self.order)
                self.order=new
                self.plans+=1
        else:
            raise ValueError("gate outside supported graph and local-Hadamard frame")
        self.materialize()
        if not self.reseal() or self.reseal():
            raise AssertionError("unexpected event")
        self.drive(5)
        self.events+=1
