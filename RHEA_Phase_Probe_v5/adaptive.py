"""Sparse tensor factors with exact fixed-bit extraction before a Hadamard."""
import numpy as np
from sparse import SparseRegister
from round3 import Register, positive

class Block:
    def __init__(self, wires, state):
        self.wires, self.state = tuple(wires), state

def from_arrays(wires, keys, values):
    s = SparseRegister(len(wires))
    s.keys, s.values = keys, values
    return Block(wires,s)

class Adaptive:
    drive, reseal = Register.drive, Register.reseal

    def __init__(self,n,split=True,limit=1<<18,skip_plus=True):
        self.blocks = [Block(range(n),SparseRegister(n))]
        self.n, self.split, self.limit = n,split,limit
        self.mantissa,self.exponent = positive(.12)
        self.peak_terms = 1
        self.skip_plus = skip_plus
        self.skips = self.splits = self.merges = 0

    def block(self,q):
        if not 0<=q<self.n:
            raise ValueError("invalid qubit")
        return next(b for b in self.blocks if q in b.wires)

    def gate(self,name,target,control=None):
        if name not in ('H','T','CX') or (name=='CX') != (control is not None) or control==target:
            raise ValueError("invalid gate")
        b = self.block(target)
        if name=='CX':
            a = self.block(control)
            if a is not b:
                # A separable singleton X=+1 eigenstate is invariant under CX.
                if self.skip_plus and len(b.wires)==1 and len(b.state.values)==2:
                    amps = b.state.values
                    if bool((amps[0]==amps[1]).item()):
                        self.skips += 1
                        return
                cost = len(a.state.keys)*len(b.state.keys)
                if cost>self.limit:
                    raise MemoryError("cross-factor gate exceeds candidate limit")
                keys = a.state.keys[:,None] | (b.state.keys[None,:] << len(a.wires))
                vals = a.state.values[:,None]*b.state.values[None,:]
                joint = from_arrays(a.wires+b.wires,keys.reshape(-1),vals.reshape(-1))
                self.blocks.remove(a)
                self.blocks.remove(b)
                self.blocks.append(joint)
                b = joint
                self.merges += 1
        pos = b.wires.index(target)
        k = len(b.state.keys)
        # A fixed bit has disjoint H destinations, so 2k output terms is exact.
        # Extraction uses k+2 terms. No thresholding of complex coefficients.
        if self.split and name=='H' and k+2<2*k and len(b.wires)>1:
            keys = b.state.keys
            bits = (keys >> pos) & 1
            first = int(bits[0].item())
            if bool((bits==first).all().item()):
                fixed = SparseRegister(1)
                fixed.keys += first
                remaining = (keys & ((1<<pos)-1)) | ((keys>>(pos+1))<<pos) if pos<62 else keys & ((1<<pos)-1)
                rest = from_arrays([w for w in b.wires if w!=target],remaining,b.state.values)
                self.blocks.remove(b)
                b = Block([target],fixed)
                self.blocks.extend([rest,b])
                pos = 0
                self.splits += 1
        if name=='H' and 2*len(b.state.keys)>self.limit:
            raise MemoryError("Hadamard exceeds candidate limit")
        c = b.wires.index(control) if control is not None else None
        b.state.gate(name,pos,c)
        self.peak_terms = max(self.peak_terms,sum(len(x.state.keys) for x in self.blocks))

    def p_one(self,q):
        b = self.block(q)
        return b.state.p_one(b.wires.index(q))

    def dense_for_test(self):
        if self.n>12:
            raise ValueError("dense reference limited to small tests")
        indices = np.arange(1<<self.n)
        v = np.ones(len(indices),dtype=complex)
        for b in self.blocks:
            local = sum(((indices>>q)&1)<<j for j,q in enumerate(b.wires))
            keys,values = b.state.arrays()
            lookup = np.zeros(1<<len(b.wires),dtype=complex)
            lookup[keys] = values
            v *= lookup[local]
        return v

def step(reg,*gate):
    reg.gate(*gate)
    if not reg.reseal() or reg.reseal():
        raise AssertionError("radius event order")
    reg.drive(5)
