"""Boomerang connectivity for square bijective S-boxes (NumPy, exact counts)."""
import numpy as np

def bct(S):
    values = [int(v, 0) if isinstance(v, str) else int(v) for v in S]
    N = len(values)
    if N < 2 or N & (N-1):
        raise ValueError("Table length must be a power of two >= 2")
    if sorted(values) != list(range(N)):
        raise ValueError("BCT requires a permutation")
    s = np.asarray(values, dtype=np.int64)
    x = np.arange(N, dtype=np.int64)
    inv = np.argsort(s)
    shifted = inv[s[None, :] ^ x[:, None]]
    return np.stack([np.count_nonzero((shifted ^ shifted[:, x ^ a]) == a, axis=1)
                     for a in x]).astype(np.int64)

def get_bct(sbox):
    if sbox.input_size != sbox.output_size or len(sbox.table) != 1 << sbox.input_size:
        raise ValueError("BCT requires a square permutation with matching dimensions")
    return bct(sbox.table)

def boomerang_uniformity(sbox):
    return int(get_bct(sbox)[1:, 1:].max())
