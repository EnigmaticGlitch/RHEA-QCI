"""Projective register for the shared isotropic RHEA radius reseal.

Physical displacement from the anchor = radius * direction. Store these factors
separately. Radius is a positive binary mantissa times 2**exponent.
"""
import math
import numpy as np

try:
    import torch
except ImportError:
    torch = None

DEVICE = ("cuda" if torch.cuda.is_available() else "cpu") if torch is not None else None
if DEVICE is None:
    try:
        from numpy._core._multiarray_umath import __cpu_features__
    except ImportError:
        from numpy.core._multiarray_umath import __cpu_features__
    BACKEND = "NumPy CPU (AVX2 available)" if __cpu_features__.get("AVX2") else "NumPy CPU"
else:
    BACKEND = "Torch " + DEVICE

def positive(x):
    if not math.isfinite(x) or x <= 0:
        raise ValueError("expected a positive finite scalar")
    return math.frexp(x)

class Register:
    def __init__(self, amplitudes, radius=0.12):
        v = np.asarray(amplitudes, dtype=np.complex128)
        if v.ndim != 1 or v.size < 2 or v.size & (v.size-1) or not np.isfinite(v).all():
            raise ValueError("expected a finite qubit state vector")
        scale = max(np.abs(v.real).max(), np.abs(v.imag).max())
        if scale == 0:
            raise ValueError("zero state")
        v = v.real/scale + 1j*(v.imag/scale)
        v /= np.linalg.norm(v)
        self._v = torch.as_tensor(v, device=DEVICE) if DEVICE else v
        self.mantissa, self.exponent = positive(radius)

    def direction(self):
        return self._v.cpu().numpy().copy() if DEVICE else self._v.copy()

    def drive(self, factor):
        """Apply a positive radial multiplier without materializing the offset."""
        mantissa, exponent = positive(factor)
        self.mantissa, shift = math.frexp(self.mantissa * mantissa)
        self.exponent += exponent + shift

    def reseal(self, gain=0.2, threshold=0.08, forced=False):
        if not 0 < gain <= 1:
            raise ValueError("gain must be in (0,1]")
        m, e = positive(threshold)
        if not forced and (self.exponent, self.mantissa) < (e, m):
            return False
        self.drive(gain)
        return True

    def gate(self, name, target, control=None):
        """Unitary gates on the encoded direction. Qubit zero is least significant."""
        n = int(self._v.shape[0]).bit_length()-1
        if not 0 <= target < n or name not in ('H','T','CX'):
            raise ValueError("invalid gate or target")
        if name == 'CX':
            if control is None or not 0 <= control < n or control == target:
                raise ValueError("invalid control")
        elif control is not None:
            raise ValueError("unexpected control")
        idx = torch.arange(1 << n, device=DEVICE) if DEVICE else np.arange(1 << n)
        low = idx[(idx & (1 << target)) == 0]
        if name == 'CX':
            low = low[(low & (1 << control)) != 0]
        high = low | (1 << target)
        a, b = self._v[low], self._v[high]
        if name == 'H':
            self._v[low], self._v[high] = (a+b)/math.sqrt(2), (a-b)/math.sqrt(2)
        elif name == 'T':
            self._v[high] = b * complex(1,1)/math.sqrt(2)
        else:
            self._v[low], self._v[high] = b, a
