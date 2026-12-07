"""Open-boundary MPS direction with the round-3 shared radial update."""
import numpy as np
from round3 import DEVICE, Register, positive, torch

def array(x):
    return torch.as_tensor(x,dtype=torch.complex128,device=DEVICE) if DEVICE else np.asarray(x,dtype=complex)

def contract(expr,*a):
    return torch.einsum(expr,*a) if DEVICE else np.einsum(expr,*a)

H=array([[1,1],[1,-1]])/np.sqrt(2)
T=array([[1,0],[0,np.exp(1j*np.pi/4)]])
CX=array([[1,0,0,0],[0,1,0,0],[0,0,0,1],[0,0,1,0]]).reshape(2,2,2,2)
SWAP=array(np.eye(4)[[0,2,1,3]]).reshape(2,2,2,2)

class BondLimit(Exception):
    def __init__(self,rank):
        self.rank=rank
        super().__init__(f"required numerical rank {rank}")

class Chain:
    drive,reseal=Register.drive,Register.reseal
    def __init__(self,n,cap=64):
        if n<1 or cap<1:
            raise ValueError("positive size and bond limit required")
        self.a=[array([1,0]).reshape(1,2,1) for _ in range(n)]
        self.mantissa,self.exponent=positive(.12)
        self.cap=cap
        self.max_bond=1
        self.count=self.peak=2*n
        self.max_removed=0.

    def split(self,matrix):
        u,s,v=(torch.linalg.svd(matrix,full_matrices=False) if DEVICE else np.linalg.svd(matrix,full_matrices=False))
        cutoff=max(matrix.shape)*np.finfo(float).eps*float(s[0].item())
        rank=int((s>cutoff).sum().item())
        if rank>self.cap:
            raise BondLimit(rank)
        if rank<len(s):
            self.max_removed=max(self.max_removed,float(s[rank].item()))
        self.max_bond=max(self.max_bond,rank)
        return u[:,:rank],s[:rank,None]*v[:rank]

    def gate(self,name,target,control=None):
        if not 0<=target<len(self.a):
            raise ValueError("invalid target")
        if name in ('H','T','Td') and control is None:
            g={'H':H,'T':T,'Td':T.conj()}[name]
            self.a[target]=contract('ij,ajb->aib',g,self.a[target])
            return
        if name not in ('CX','SWAP') or control is None or not 0<=control<len(self.a) or abs(control-target)!=1:
            raise ValueError("two-site operations require adjacent qubits")
        i=min(control,target)
        g=SWAP if name=='SWAP' else CX
        if name=='CX' and control>target:
            g=g.permute(1,0,3,2) if DEVICE else g.transpose(1,0,3,2)
        a,b=self.a[i:i+2]
        theta=contract('ais,sjb->aijb',a,b)
        new=contract('xyij,aijb->axyb',g,theta)
        left,right=self.split(new.reshape(2*a.shape[0],2*b.shape[-1]))
        rank=left.shape[-1]
        sites=[left.reshape(a.shape[0],2,rank),right.reshape(rank,2,b.shape[-1])]
        self.count+=sum(x.numel() if DEVICE else x.size for x in sites)-sum(x.numel() if DEVICE else x.size for x in (a,b))
        self.peak=max(self.peak,self.count)
        self.a[i:i+2]=sites

    def x_expectation(self,q):
        """Unnormalized <psi|X_q|psi> by contraction across the full chain."""
        env=array([[1]])
        for i,a in enumerate(self.a):
            ket=a[:,[1,0],:] if i==q else a
            env=contract('ab,ais,bit->st',env,a.conj(),ket)
        return env.item()

    def amplitude(self,bits):
        if len(bits)!=len(self.a):
            raise ValueError("one binary digit per site required")
        v=array([1])
        for b,a in zip(bits,self.a):
            v=v@a[:,b,:]
        return v.item()

    @classmethod
    def from_blocks(cls,old,cap=64,entry_limit=4096):
        """Migrate contiguous blocks with bounded local dense scratch."""
        dst=cls(old.n,cap)
        for block in old.blocks:
            wires=sorted(block.wires)
            width=len(wires)
            if wires!=list(range(wires[0],wires[0]+width)) or 2**width>entry_limit:
                raise ValueError("migration requires contiguous blocks within the local workspace limit")
            keys,values=block.state.arrays()
            # New flattened order places the lowest numbered site first/MSB.
            ids=sum(((keys>>block.wires.index(q))&1)<<(width-1-j) for j,q in enumerate(wires))
            local=np.zeros(2**width,complex)
            local[ids]=values
            tail=array(local)
            r=1
            for q in wires[:-1]:
                u,tail=dst.split(tail.reshape(2*r,-1))
                dst.a[q]=u.reshape(r,2,-1)
                r=u.shape[-1]
            dst.a[wires[-1]]=tail.reshape(r,2,1)
        dst.count=dst.peak=sum(int(np.prod(a.shape)) for a in dst.a)
        dst.mantissa,dst.exponent=old.mantissa,old.exponent
        return dst
