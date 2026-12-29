import importlib.util, numpy as np, json, collections
spec=importlib.util.spec_from_file_location("v480","/home/hatch/workspace/user/files/Tlog_V4_8_0_Universel_Candidate__1.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def gen(kind,seed):
    rng=np.random.default_rng(seed); n=400
    if kind=="durable": s=np.concatenate([rng.normal(0,.4,200),rng.normal(2.5,1.8,200)])
    elif kind=="transient": s=rng.normal(0,.4,n); s[170:230]+=rng.normal(3,1.5,60)
    elif kind=="bell": s=rng.normal(0,.4,n); s[130:270]=rng.normal(0,2.0,140)
    elif kind=="ar1":
        s=np.zeros(n); e=rng.normal(0,1,n)
        for i in range(1,n): s[i]=.8*s[i-1]+e[i]
    elif kind=="garch":
        s=np.zeros(n); v=np.ones(n); e=rng.normal(0,1,n)
        for i in range(1,n): v[i]=.05+.1*s[i-1]**2+.85*v[i-1]; s[i]=np.sqrt(v[i])*e[i]
    return s
res={}
for kind in ["durable","transient","bell","ar1","garch"]:
    c=collections.Counter(); labels=collections.Counter(); bell=0
    for seed in range(20261229,20261237):
        s=gen(kind,seed); X=np.column_stack([s,np.roll(s,1),np.abs(s)])
        tr=m._v470_compute_zgap_trajectory(s,X,axis_mode="TEMPORAL_ORDERED",n_windows=5,std_null_floor=0.15,n_null=7,seed=42)
        c[tr.get("status")]+=1; labels[(tr.get("dynamic_signature_trio") or {}).get("speed_and_persistence",{}).get("regime_dynamics_label")]+=1
        bell+= bool(tr.get("bump_detected"))
    res[kind]={"status":dict(c),"trio":dict(labels),"bell_detected":bell,"n":8}
    print(kind,res[kind])
json.dump(res,open("/home/hatch/workspace/tlog-prive-niveau-superieur/checkpoints/v480/resultats.json","w"),indent=2)
