import importlib.util, numpy as np, json, math, os
from concurrent.futures import ProcessPoolExecutor

BASE="/home/hatch/workspace/tlog-prive-niveau-superieur/checkpoints/candidates_v480"
V480="/home/hatch/workspace/user/files/Tlog_V4_8_0_Universel_Candidate__1.py"
_m=None
def mod():
    global _m
    if _m is None:
        spec=importlib.util.spec_from_file_location("v480",V480)
        _m=importlib.util.module_from_spec(spec); spec.loader.exec_module(_m)
    return _m

# ---------- generators bell ----------
def gen_bell(kind,seed):
    rng=np.random.default_rng(seed); n=400
    if kind=="blanc": s=rng.normal(0,1,n)
    elif kind=="ar1_06":
        s=np.zeros(n); e=rng.normal(0,1,n)
        for i in range(1,n): s[i]=.6*s[i-1]+e[i]
    elif kind=="ar2":
        s=np.zeros(n); e=rng.normal(0,1,n)
        for i in range(2,n): s[i]=1.1*s[i-1]-.35*s[i-2]+e[i]
    elif kind=="garch_doux":
        s=np.zeros(n); v=np.ones(n); e=rng.normal(0,1,n)
        for i in range(1,n): v[i]=.08+.06*s[i-1]**2+.88*v[i-1]; s[i]=np.sqrt(v[i])*e[i]
    elif kind=="burst_moy":
        s=rng.normal(0,.4,n); s[170:230]+=rng.normal(3,1.5,60)
    elif kind=="cloche_var":
        s=rng.normal(0,.4,n); s[140:260]=rng.normal(0,2.2,120)
    elif kind=="burst_freq":
        t=np.arange(n); s=.5*np.sin(2*np.pi*t/40)+rng.normal(0,.3,n)
        s[170:230]=1.8*np.sin(2*np.pi*t[170:230]/6)+rng.normal(0,.3,60)
    elif kind=="durable_shift":
        s=np.concatenate([rng.normal(0,.4,200),rng.normal(2.5,1.8,200)])
    elif kind=="durable_rampe_var":
        sd=np.linspace(.4,2.4,n); s=rng.normal(0,1,n)*sd
    elif kind=="ar1_09":
        s=np.zeros(n); e=rng.normal(0,1,n)
        for i in range(1,n): s[i]=.9*s[i-1]+e[i]
    elif kind=="garch_fort":
        s=np.zeros(n); v=np.ones(n); e=rng.normal(0,1,n)
        for i in range(1,n): v[i]=.03+.16*s[i-1]**2+.82*v[i-1]; s[i]=np.sqrt(v[i])*e[i]
    elif kind=="memoire_longue":
        # somme AR à échelles multiples (approximation fractionnaire)
        s=np.zeros(n)
        for rho,w in [(0.98,1.0),(0.9,.7),(0.6,.5),(0.2,.4)]:
            x=np.zeros(n); e=rng.normal(0,1,n)
            for i in range(1,n): x[i]=rho*x[i-1]+e[i]
            s+=w*x/np.std(x)
    elif kind=="markov":
        st=np.zeros(n,dtype=int)
        for i in range(1,n): st[i]=st[i-1] if rng.random()<.985 else 1-st[i-1]
        s=np.where(st==0,rng.normal(-1.2,.5,n),rng.normal(1.2,.5,n))
    else: raise ValueError(kind)
    return s

def bell_one(args):
    kind,seed=args
    s=gen_bell(kind,seed); X=np.column_stack([s,np.roll(s,1),np.abs(s)])
    tr=mod()._v470_compute_zgap_trajectory(s,X,axis_mode="TEMPORAL_ORDERED",n_windows=5,std_null_floor=0.15,n_null=7,seed=42)
    pts=tr.get("points") or []
    pk=tr.get("peak_window_idx")
    zone=None
    if pk is not None and 0<=pk<len(pts):
        zone=[pts[pk].get("start"),pts[pk].get("end")]
    return {"kind":kind,"seed":seed,"bump_score":tr.get("bump_score"),
            "amp":(tr.get("amplitude_range") or {}).get("z_gap_guarded"),
            "bump_detected_orig":bool(tr.get("bump_detected")),"status":tr.get("status"),
            "peak_window_idx":pk,"zone":zone}

def run_bell():
    cal_kinds=["blanc","ar1_06","ar2","garch_doux"]
    cal=[(k,20270101+i) for k in cal_kinds for i in range(10)]
    test_kinds=["burst_moy","cloche_var","burst_freq","durable_shift","durable_rampe_var",
                "ar1_09","garch_fort","memoire_longue","markov"]
    test=[(k,20270201+i) for k in test_kinds for i in range(12)]
    with ProcessPoolExecutor(max_workers=2) as ex:
        cal_res=list(ex.map(bell_one,cal))
        test_res=list(ex.map(bell_one,test))
    def det(r,b,a): return r["bump_score"] is not None and r["amp"] is not None and r["bump_score"]>=b and r["amp"]>=a
    grid=[(b,a) for b in (1.5,2.0,2.5,3.0) for a in (3.0,3.5,4.0,4.5)]
    chosen=None
    for b,a in sorted(grid,key=lambda ba: ba[0]/1.5+ba[1]/3.0):
        fp=np.mean([det(r,b,a) for r in cal_res])
        if fp<=0.05: chosen=(b,a,float(fp)); break
    if chosen is None:
        b,a=3.0,4.5; chosen=(b,a,float(np.mean([det(r,b,a) for r in cal_res])))
    b,a,cal_fp=chosen
    out={"calibration":{"bump_threshold":b,"amp_threshold":a,"fausses_calibration":cal_fp,"n":len(cal_res),
                        "fausses_orig":float(np.mean([r["bump_detected_orig"] for r in cal_res]))},
         "par_type":{},"records":test_res,"cal_records":cal_res}
    for k in test_kinds:
        rs=[r for r in test_res if r["kind"]==k]
        out["par_type"][k]={"n":len(rs),"detectes":int(sum(det(r,b,a) for r in rs)),
                            "taux":float(np.mean([det(r,b,a) for r in rs])),
                            "detectes_orig":int(sum(r["bump_detected_orig"] for r in rs))}
    trans=[r for r in test_res if r["kind"] in ("burst_moy","cloche_var","burst_freq")]
    wit=[r for r in test_res if r["kind"] in ("ar1_09","garch_fort","memoire_longue","markov")]
    dur=[r for r in test_res if r["kind"] in ("durable_shift","durable_rampe_var")]
    det_trans=[r for r in trans if det(r,b,a)]
    zone_ok=[r for r in det_trans if r["zone"] and r["zone"][0] is not None and r["zone"][0]<=200<=r["zone"][1]]
    out["portes"]={
        "fausses_temoins_pool":float(np.mean([det(r,b,a) for r in wit])),
        "puissance_transitoire_pool":float(np.mean([det(r,b,a) for r in trans])),
        "puissance_min_type":float(min(out["par_type"][k]["taux"] for k in ("burst_moy","cloche_var","burst_freq"))),
        "durable_classe_bell":float(np.mean([det(r,b,a) for r in dur])),
        "zone_contient_centre":float(len(zone_ok)/len(det_trans)) if det_trans else None,
        "n_detectes_transitoires":len(det_trans)}
    p=out["portes"]
    out["tenue"]=bool(p["fausses_temoins_pool"]<=0.075 and p["puissance_transitoire_pool"]>=0.80
                      and p["puissance_min_type"]>=0.667 and p["durable_classe_bell"]<=0.25
                      and (p["zone_contient_centre"] or 0)>=0.80)
    return out

# ---------- direction ----------
def erank_pr(X):
    Xs=(X-X.mean(0))/X.std(0)
    sv=np.linalg.svd(Xs,compute_uv=False); lam=sv*sv; tot=lam.sum()
    pi=lam/tot; pi=pi[pi>1e-15]
    return float(math.exp(-np.sum(pi*np.log(pi)))), float(tot*tot/np.sum(lam*lam))

def gen_dir(kind,seed):
    rng=np.random.default_rng(seed); n=600; p=6; t=np.linspace(0,1,n)
    if kind in ("facteur_monte","facteur_descend"):
        load=np.linspace(.15,2.2,n) if kind=="facteur_monte" else np.linspace(2.2,.15,n)
        f=rng.normal(0,1,n)[:,None]; X=load[:,None]*f+rng.normal(0,1,(n,p))
    elif kind in ("couplage_monte","couplage_descend"):
        rho=np.linspace(.05,.92,n) if kind=="couplage_monte" else np.linspace(.92,.05,n)
        X=np.zeros((n,p)); common=np.zeros(n); e=rng.normal(0,1,n)
        for i in range(1,n): common[i]=.8*common[i-1]+e[i]
        for j in range(p):
            x=np.zeros(n); ej=rng.normal(0,1,n)
            for i in range(1,n): x[i]=.8*x[i-1]+ej[i]
            X[:,j]=rho*common+np.sqrt(1-rho**2)*x
    elif kind in ("concentration_monte","activation_bruit"):
        # concentration: variance se concentre sur 1 axe; activation: axes dormants s'activent
        if kind=="concentration_monte":
            scales=np.column_stack([np.linspace(1,4,n)]+[np.linspace(1,.15,n)]*5)
        else:
            scales=np.column_stack([np.ones(n)]+[np.linspace(.05,1.6,n)]*5)
        Q,_=np.linalg.qr(rng.normal(0,1,(p,p)))
        X=(rng.normal(0,1,(n,p))*scales)@Q.T
    else: raise ValueError(kind)
    return X

def run_direction():
    kinds={"facteur_monte":-1,"couplage_monte":-1,"concentration_monte":-1,
           "facteur_descend":1,"couplage_descend":1,"activation_bruit":1}
    recs=[]
    for k,sign in kinds.items():
        for i in range(12):
            X=gen_dir(k,20270301+i)
            wins=np.array_split(X,6)
            er=[erank_pr(w)[0] for w in wins]; pr=[erank_pr(w)[1] for w in wins]
            d_er=float(np.mean(er[-2:])-np.mean(er[:2])); d_pr=float(np.mean(pr[-2:])-np.mean(pr[:2]))
            recs.append({"kind":k,"signe_attendu":sign,"delta_erank":d_er,"delta_pr":d_pr,
                         "erank_correct":bool(np.sign(d_er)==sign),"pr_correct":bool(np.sign(d_pr)==sign)})
    out={"records":recs,"par_type":{}}
    for k in kinds:
        rs=[r for r in recs if r["kind"]==k]
        out["par_type"][k]={"erank":float(np.mean([r["erank_correct"] for r in rs])),
                            "pr":float(np.mean([r["pr_correct"] for r in rs])),
                            "delta_erank_median":float(np.median([r["delta_erank"] for r in rs])),
                            "delta_pr_median":float(np.median([r["delta_pr"] for r in rs]))}
    for fam,key in [("erank","erank_correct"),("pr","pr_correct")]:
        out[fam]={"pool":float(np.mean([r[key] for r in recs])),
                  "confinement":float(np.mean([r[key] for r in recs if r["signe_attendu"]<0])),
                  "divergence":float(np.mean([r[key] for r in recs if r["signe_attendu"]>0]))}
    out["tenue"]=bool(all(out[f]["pool"]>=0.80 and out[f]["confinement"]>=0.75 and out[f]["divergence"]>=0.75
                          for f in ("erank","pr")))
    return out

# ---------- VAR1 nulls ----------
def scan_stat(X):
    n=len(X); best=0.0
    sd=X.std(0); sd[sd<1e-12]=1
    Z=X/sd
    c=np.vstack([np.zeros((1,X.shape[1])),np.cumsum(Z,0)])
    for k in range(int(.15*n),int(.85*n)+1,5):
        d=c[k]/k-(c[n]-c[k])/(n-k)
        v=float(np.linalg.norm(d)*math.sqrt(k*(n-k)/n))
        best=max(best,v)
    return best

def var1_surrogate(X,rng,ridge=1.0):
    Xc=X-X.mean(0); A_mat=Xc[:-1]; Y=Xc[1:]
    A=np.linalg.solve(A_mat.T@A_mat+ridge*np.eye(X.shape[1]),A_mat.T@Y).T
    # stabilité: borner rayon spectral
    ev=np.max(np.abs(np.linalg.eigvals(A)))
    if ev>=0.98: A*=0.98/ev
    resid=Y-A_mat@A.T
    out=np.zeros_like(Xc); out[0]=Xc[rng.integers(len(Xc))]
    idx=rng.integers(0,len(resid),len(Xc)-1)
    for i in range(1,len(Xc)): out[i]=A@out[i-1]+resid[idx[i-1]]
    return out+X.mean(0)

def block_surrogate(X,rng):
    n=len(X); L=n//4; parts=[]
    while sum(len(p) for p in parts)<n:
        st=rng.integers(0,n); idx=[(st+j)%n for j in range(L)]; parts.append(X[idx])
    return np.vstack(parts)[:n]

def phase_surrogate(X,rng):
    F=np.fft.rfft(X-X.mean(0),axis=0)
    ph=np.exp(1j*rng.uniform(0,2*np.pi,len(F))); ph[0]=1
    if len(X)%2==0: ph[-1]=1
    return np.fft.irfft(F*ph[:,None],n=len(X),axis=0)+X.mean(0)

def gen_var(kind,seed):
    rng=np.random.default_rng(seed); n=800; p=4
    if kind=="markov_persistant":
        st=np.zeros(n,dtype=int)
        for i in range(1,n): st[i]=st[i-1] if rng.random()<.99 else 1-st[i-1]
        mu=np.where(st==0,-1.0,1.0)[:,None]
        X=mu+rng.normal(0,.6,(n,p))
    elif kind=="vol_stochastique":
        h=np.zeros(n); e=rng.normal(0,1,n)
        for i in range(1,n): h[i]=.97*h[i-1]+.25*e[i]
        X=np.exp(h/2)[:,None]*rng.normal(0,1,(n,p))
    elif kind=="memoire_longue_mv":
        X=np.zeros((n,p))
        for j in range(p):
            s=np.zeros(n)
            for rho,w in [(0.99,1.0),(0.92,.7),(0.6,.5)]:
                x=np.zeros(n); e=rng.normal(0,1,n)
                for i in range(1,n): x[i]=rho*x[i-1]+e[i]
                s+=w*x/np.std(x)
            X[:,j]=s
    elif kind=="shift_moyenne":
        X=rng.normal(0,1,(n,p)); X[n//2:]+=1.1
        # dépendance AR légère
        for i in range(1,n): X[i]=.5*X[i-1]+np.sqrt(.75)*X[i]
    elif kind=="shift_volatilite":
        X=rng.normal(0,1,(n,p)); X[n//2:]*=2.6
    else: raise ValueError(kind)
    return X

def var_one(args):
    kind,seed=args; X=gen_var(kind,seed); obs=scan_stat(X)
    rng=np.random.default_rng(seed+777)
    res={"kind":kind,"seed":seed,"obs":obs}
    for name,fn in [("var1",var1_surrogate),("blocs",block_surrogate),("phases",phase_surrogate)]:
        cnt=0
        for _ in range(49):
            if scan_stat(fn(X,rng))>=obs: cnt+=1
        res[name+"_p"]=(1+cnt)/50; res[name+"_alerte"]=bool((1+cnt)/50<0.05)
    return res

def run_var():
    kinds=["markov_persistant","vol_stochastique","memoire_longue_mv","shift_moyenne","shift_volatilite"]
    jobs=[(k,20270401+i) for k in kinds for i in range(16)]
    with ProcessPoolExecutor(max_workers=2) as ex:
        recs=list(ex.map(var_one,jobs))
    out={"records":recs,"par_type":{}}
    for k in kinds:
        rs=[r for r in recs if r["kind"]==k]
        out["par_type"][k]={name:float(np.mean([r[name+"_alerte"] for r in rs]))
                            for name in ("var1","blocs","phases")}
    wit=[r for r in recs if r["kind"] in kinds[:3]]; tr=[r for r in recs if r["kind"] in kinds[3:]]
    out["portes"]={name:{"fausses":float(np.mean([r[name+"_alerte"] for r in wit])),
                         "puissance":float(np.mean([r[name+"_alerte"] for r in tr]))}
                   for name in ("var1","blocs","phases")}
    out["tenue"]=bool(out["portes"]["var1"]["fausses"]<=0.075 and out["portes"]["var1"]["puissance"]>=0.50)
    return out

if __name__=="__main__":
    import sys
    which=sys.argv[1] if len(sys.argv)>1 else "all"
    res={}
    if which in ("all","direction"): res["direction"]=run_direction(); print("direction",res["direction"]["erank"],res["direction"]["pr"],res["direction"]["tenue"],flush=True)
    if which in ("all","var"): res["var1"]=run_var(); print("var1",res["var1"]["portes"],res["var1"]["tenue"],flush=True)
    if which in ("all","bell"): res["bell"]=run_bell(); print("bell",res["bell"]["calibration"],res["bell"]["portes"],res["bell"]["tenue"],flush=True)
    fn=os.path.join(BASE,f"resultats_{which}.json")
    json.dump(res,open(fn,"w"),indent=2,ensure_ascii=False)
    print("ecrit",fn)
