"""Sparse, signed-64-bit basis indices (1..63 qubits), complex128 coefficients."""
import numpy as np
from round3 import DEVICE, Register, positive, torch

class SparseRegister:
    # These methods use only the two-part scalar radius from the RHEA register.
    drive = Register.drive
    reseal = Register.reseal

    def __init__(self, n, radius=.12):
        if not 1 <= n <= 63:
            raise ValueError("signed index implementation supports 1..63 qubits")
        self.n = n
        self.mantissa, self.exponent = positive(radius)
        self.keys = np.array([0],dtype=np.int64)
        self.values = np.array([1+0j],dtype=np.complex128)
        if DEVICE:
            self.keys = torch.as_tensor(self.keys,device=DEVICE)
            self.values = torch.as_tensor(self.values,device=DEVICE)
        self.peak = 1
        self.max_candidates = 1

    def gate(self, name, target, control=None):
        if not 0 <= target < self.n:
            raise ValueError("invalid target")
        keys, values = self.keys, self.values
        bit = 1 << target
        high = (keys & bit) != 0
        if name == "CX":
            if control is None or not 0 <= control < self.n or control == target:
                raise ValueError("invalid control")
            self.keys = keys ^ (((keys >> control) & 1) << target)
            return
        if control is not None:
            raise ValueError("unexpected control")
        if name == "T":
            values[high] *= complex(1,1)/np.sqrt(2)
            return
        if name != "H":
            raise ValueError("unknown gate")
        # Both input branches contribute to each output. Drop only exact zeros.
        concatenate = torch.cat if DEVICE else np.concatenate
        destinations = concatenate((keys & ~bit,keys | bit))
        signed = values.clone() if DEVICE else values.copy()
        signed[high] *= -1
        contributions = concatenate((values,signed))/np.sqrt(2)
        self.max_candidates = max(self.max_candidates,len(contributions))
        if DEVICE:
            unique,inverse = torch.unique(destinations,return_inverse=True)
            sums = torch.zeros_like(unique,dtype=values.dtype)
            sums.index_add_(0,inverse,contributions)
        else:
            unique,inverse = np.unique(destinations,return_inverse=True)
            sums = np.zeros(len(unique),dtype=values.dtype)
            np.add.at(sums,inverse,contributions)
        keep = sums != 0
        self.keys,self.values = unique[keep],sums[keep]
        self.peak = max(self.peak,len(self.keys))

    def p_one(self, target):
        if not 0 <= target < self.n:
            raise ValueError("invalid target")
        subset = self.values[(self.keys & (1 << target)) != 0]
        return float((abs(subset)**2).sum().item())

    def arrays(self):
        if DEVICE:
            return self.keys.cpu().numpy(), self.values.cpu().numpy()
        return self.keys,self.values
