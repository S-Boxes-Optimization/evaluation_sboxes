"""Exact component, differential and avalanche metrics; optional Markov analysis."""
import numpy as np
from evaluation.boomerang import bct
from evaluation.markov_chains.convergence import uniform_kernel, convergence_metrics

def evaluate_sbox(sbox, *, markov=True, max_steps=256):
    n,m=int(sbox.input_size),int(sbox.output_size)
    if not (1<=n<=8 and 1<=m<=8):
        raise ValueError("Supported bit widths: 1..8")
    N,M=1<<n,1<<m
    raw=[int(v,0) if isinstance(v,str) else int(v) for v in sbox.table]
    if len(raw)!=N or any(v<0 or v>=M for v in raw):
        raise ValueError("Invalid S-box dimensions or values")
    s=np.asarray(raw,dtype=np.int64)
    x=np.arange(N); b=np.arange(M)
    weight=np.array([i.bit_count() for i in range(max(N,M))])
    perm=n==m and len(set(raw))==N
    ddt=np.stack([np.bincount(s ^ s[x^a],minlength=M) for a in x])
    D=ddt[1:]; p=D/N
    log=np.zeros_like(p); np.log2(p,out=log,where=p>0)
    # W[a,b] is the signed Walsh coefficient, including a=0 for unbalanced components.
    W=(1-2*(weight[s[:,None]&b[None,:]]%2)).astype(np.int64)
    anf=((1-W)//2).copy()
    for i in range(n):
        mask=1<<i; ids=x[(x&mask)!=0]
        anf[ids]^=anf[ids^mask]
    degrees=np.max(np.where(anf[:,1:]!=0,weight[x,None],0),axis=0)
    h=1
    while h<N:
        v=W.reshape(-1,2*h,M)
        a,c=v[:,:h].copy(),v[:,h:].copy()
        v[:,:h],v[:,h:]=a+c,a-c
        h*=2
    max_w=int(np.abs(W[:,1:]).max())
    # Autocorrelation via inverse Walsh of squared component coefficients.
    ac=W[:,1:]**2
    h=1
    while h<N:
        v=ac.reshape(-1,2*h,M-1)
        a,c=v[:,:h].copy(),v[:,h:].copy()
        v[:,:h],v[:,h:]=a+c,a-c
        h*=2
    ac//=N
    sac=[]; bic=[]
    for i in range(n):
        flips=((s ^ s[x^(1<<i)])[:,None] >> np.arange(m))&1
        sac.append(flips.mean(0))
        z=flips-flips.mean(0)
        denom=np.sqrt((z*z).sum(0))
        for j in range(m):
            for k in range(j+1,m):
                if denom[j]*denom[k]>0: bic.append(abs(float(z[:,j]@z[:,k]/(denom[j]*denom[k]))))
    sac=np.asarray(sac)
    diffa,diffb=np.nonzero(D)
    lina,linb=np.nonzero(W[:,1:])
    histogram=np.bincount(s,minlength=M)
    out=dict(name=sbox.name,input_size=n,output_size=m,bijective=perm,
             balanced=bool(np.all(histogram==N/M)),distinct_outputs=len(set(raw)),
             non_linearity=(N-max_w)/2, nonlinearity_normalized=1-max_w/N,
             max_walsh=max_w,max_linear_correlation=max_w/N,
             linear_approximation_probability=(1+max_w/N)/2,
             uniformity=int(D.max()),max_ddt=int(ddt.max()),max_differential_probability=float(p.max()),
             differential_support_mean=float((D>0).sum(1).mean()),
             differential_entropy_min=float((-(p*log).sum(1)).min()),
             differential_entropy_mean=float((-(p*log).sum(1)).mean()),
             differential_branch_number=int((weight[diffa+1]+weight[diffb]).min()),
             linear_branch_number=int((weight[lina]+weight[linb+1]).min()),
             algebraic_degree=int(degrees.max()),min_component_degree=int(degrees.min()),
             autocorrelation_max=int(np.abs(ac[1:]).max()),
             avg_sac=float(sac.mean()),max_std_sac=float(sac.std(1).max()),
             sac_mean_abs_error=float(np.abs(sac-.5).mean()),sac_max_abs_error=float(np.abs(sac-.5).max()),
             bic_max_abs_correlation=max(bic,default=None),bic_defined_pairs=len(bic),
             fixed_points=int((s==x).sum()) if n==m else None,
             opposite_fixed_points=int((s==(x^(N-1))).sum()) if n==m else None,
             boomerang_uniformity=None,boomerang_status="not_applicable",
             markov_status="not_applicable")
    if perm:
        B=bct(raw)[1:,1:]
        out.update(boomerang_uniformity=int(B.max()),boomerang_status="computed",
                   boomerang_probability=float(B.max()/N),boomerang_mean=float(B.mean()))
        visited=set(); lengths=[]
        for i in range(N):
            if i in visited: continue
            j=i; length=0
            while j not in visited:
                visited.add(j); length+=1; j=raw[j]
            lengths.append(length)
        out.update(cycle_count=len(lengths),max_cycle_length=max(lengths))
        if markov:
            out.update(convergence_metrics(uniform_kernel(ddt),max_steps=max_steps))
        else: out["markov_status"]="disabled"
    return out
