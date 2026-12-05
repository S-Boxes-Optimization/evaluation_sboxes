"""Uniform-target differential-chain diagnostics; no silent conditioning."""
from math import gcd
import numpy as np

def uniform_kernel(ddt):
    d = np.asarray(ddt, dtype=float)
    if d.ndim != 2 or d.shape[0] != d.shape[1] or d.shape[0] < 2:
        raise ValueError("A square permutation is required")
    N = d.shape[0]
    P = d[1:, 1:] / N
    if not (np.allclose(P.sum(0), 1) and np.allclose(P.sum(1), 1)):
        raise ValueError("Nonzero-difference kernel is not doubly stochastic")
    return P

def graph_period(P):
    adj = P > 0
    k = len(P)
    def bfs(A):
        dist = np.full(k, -1, dtype=int)
        dist[0] = 0
        queue = [0]
        for i in queue:
            for j in np.flatnonzero(A[i]):
                if dist[j] < 0:
                    dist[j] = dist[i] + 1
                    queue.append(j)
        return dist
    d = bfs(adj)
    if (d < 0).any() or (bfs(adj.T) < 0).any():
        return False, None
    period = 0
    for i, j in zip(*np.nonzero(adj)):
        period = gcd(period, abs(int(d[i]+1-d[j])))
    return True, period

def convergence_metrics(P, max_steps=256, rounds=(1,2,3,4,5,8,16,32)):
    P = np.asarray(P, dtype=float)
    if P.ndim != 2 or P.shape[0] != P.shape[1] or len(P)<1 or not np.isfinite(P).all() or (P<0).any():
        raise ValueError("Invalid transition matrix")
    if not (np.allclose(P.sum(0), 1) and np.allclose(P.sum(1), 1)):
        raise ValueError("Uniform target requires a doubly stochastic kernel")
    k = len(P)
    J = np.full_like(P, 1/k)
    irreducible, period = graph_period(P)
    ergodic = irreducible and period == 1
    centered = P-J
    rho = float(np.max(np.abs(np.linalg.eigvals(centered))))
    sigma = float(np.linalg.svd(centered, compute_uv=False)[0])
    delta = max(float(np.abs(P-row).sum(axis=1).max()/2) for row in P)
    out = dict(markov_status="ergodic" if ergodic else "nonergodic",
               markov_irreducible=irreducible, markov_period=period,
               markov_reversible=bool(np.allclose(P,P.T)),
               uniform_stationarity_error=float(np.abs(P.sum(0)-1).sum()/ (2*k)),
               slem=min(1.,rho), spectral_gap=max(0.,1-rho),
               singular_contraction=min(1.,sigma), dobrushin=min(1.,delta))
    cache = {}
    def power(t):
        if t not in cache:
            Q = np.linalg.matrix_power(P,t)
            positive = Q > 0
            logs = np.zeros_like(Q)
            np.log2(Q*k, out=logs, where=positive)
            cache[t] = (float(np.abs(Q-J).sum(1).max()/2), float(Q.max()),
                        float(np.sqrt(((Q-J)**2).sum(1).max())),
                        float((Q*logs).sum(1).max()),
                        float((k*((Q-J)**2).sum(1)).max()),
                        float(max(0.,1-k*Q.min())))
        return cache[t]
    for t in rounds:
        for name,val in zip(("tv","max_probability","l2","kl_bits","chi2","separation"),power(t)):
            out[f"markov_{name}_{t}"] = val
    for eps,label in ((.25,"025"),(.01,"001"),(.0001,"0001")):
        key = "mixing_time_"+label
        if not ergodic:
            # For these thresholds, an irreducible periodic or reducible doubly
            # stochastic chain cannot mix from every state (worst TV >= 1/2).
            out[key],out[key+"_status"] = None,"nonergodic"
        elif power(0)[0] <= eps:
            out[key],out[key+"_status"] = 0,"reached"
        elif power(max_steps)[0] > eps:
            out[key],out[key+"_status"] = None,"censored"
        else:
            lo,hi=0,max_steps
            while hi-lo>1:
                mid=(lo+hi)//2
                if power(mid)[0] <= eps: hi=mid
                else: lo=mid
            out[key],out[key+"_status"] = hi,"reached"
    return out
