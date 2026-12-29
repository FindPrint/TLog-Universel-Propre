import importlib.util, json, pathlib, numpy as np, csv, collections
ROOT=pathlib.Path.home()/"workspace/tlog-prive-niveau-superieur"
spec=importlib.util.spec_from_file_location("mono",ROOT/"monolith/TLog_Universel_Propre.py")
mono=importlib.util.module_from_spec(spec); spec.loader.exec_module(mono)
def read(X,names=None):
    names=names or [f"f{j}" for j in range(X.shape[1])]
    return mono.direction_rang(names,np.asarray(X,float),windows=6,explicite=True)
# A
recs=[]
seed=20270200
for a in [0.2,0.4,0.7]:
 for sig in [1.0,2.0]:
  for direction,lo,hi,lab in [("confinement",a/2,a,"COMPRESSION"),("divergence",a,a/2,"EXPANSION")]:
   for rep in range(24):
    seed+=1; rng=np.random.default_rng(seed); n,p=600,6
    load=np.linspace(lo,hi,n)[:,None]; X=load*rng.normal(0,1,(n,1))+rng.normal(0,sig,(n,p))
    o=read(X); recs.append({"a":a,"sigma":sig,"direction":direction,"seed":seed,
      **{f"{f}_delta":o["familles"][f]["delta"] for f in ["d_erank","d_pr"]},
      **{f"{f}_ok":o["familles"][f]["etiquette"]==lab for f in ["d_erank","d_pr"]},
      **{f"{f}_etiquette":o["familles"][f]["etiquette"] for f in ["d_erank","d_pr"]}})
A={}
for f in ["d_erank","d_pr"]:
 A[f]={"pool":float(np.mean([r[f+"_ok"] for r in recs])),
       **{d:float(np.mean([r[f+"_ok"] for r in recs if r["direction"]==d])) for d in ["confinement","divergence"]},
       "par_cellule":{f"a{a}_s{s}_{d}":float(np.mean([r[f+"_ok"] for r in recs if r["a"]==a and r["sigma"]==s and r["direction"]==d])) for a in [0.2,0.4,0.7] for s in [1.0,2.0] for d in ["confinement","divergence"]},
       "neutre":float(np.mean([r[f+"_etiquette"]=="NEUTRE" for r in recs]))}
A["porte"]=all(A[f]["pool"]>=.8 and A[f]["confinement"]>=.75 and A[f]["divergence"]>=.75 for f in A if f.startswith("d_"))
# bootstrap stability helper
def stability(X,base,rng,B=199,block=12):
    n=len(X); starts=np.arange(n); counts={"d_erank":0,"d_pr":0}; valid=0
    signs={f:np.sign(base["familles"][f]["delta"]) for f in counts}
    for b in range(B):
        idx=[]
        while len(idx)<n:
            s=rng.integers(0,n); idx.extend([(s+j)%n for j in range(block)])
        o=read(X[idx[:n]])
        if o.get("statut")!="DIRECTION_RANG_DESCRIPTIVE": continue
        valid+=1
        for f in counts: counts[f]+=np.sign(o["familles"][f]["delta"])==signs[f]
    return {f:counts[f]/valid if valid else None for f in counts}
# B ERA5
z=np.load(ROOT/"checkpoints/reel_tlog/donnees/grille_mensuelle.npz")
rng=np.random.default_rng(20270299); Brecs=[]
for var in ["temperature_2m_mean","precipitation_sum","wind_speed_10m_max"]:
 arr=z[var].astype(float) #240,12,24 anomalies calendar month
 anom=arr.copy()
 for m in range(12): anom[m::12]-=arr[m::12].mean(axis=0)
 for lon in range(24):
    X=anom[:,:,lon]; o=read(X,[f"lat{int(v)}" for v in z["lats"]])
    st=stability(X,o,rng)
    Brecs.append({"variable":var,"lon":int(z["lons"][lon]),"accord":o["accord_familles"],
      **{f"{f}_delta":o["familles"][f]["delta"] for f in ["d_erank","d_pr"]},
      **{f"{f}_etiquette":o["familles"][f]["etiquette"] for f in ["d_erank","d_pr"]},
      **{f"{f}_stabilite":st[f] for f in ["d_erank","d_pr"]}})
B={"accord":float(np.mean([r["accord"] for r in Brecs]))}
for f in ["d_erank","d_pr"]:
 B[f]={"neutre":float(np.mean([r[f+"_etiquette"]=="NEUTRE" for r in Brecs])),
       "stable80":float(np.mean([r[f+"_stabilite"]>=.8 for r in Brecs])),
       "stabilite_mediane":float(np.median([r[f+"_stabilite"] for r in Brecs])),
       "etiquettes":dict(collections.Counter(r[f+"_etiquette"] for r in Brecs)),
       "par_variable":{v:{"accord":float(np.mean([r["accord"] for r in Brecs if r["variable"]==v])),
                           "stable80":float(np.mean([r[f+"_stabilite"]>=.8 for r in Brecs if r["variable"]==v]))}
                       for v in ["temperature_2m_mean","precipitation_sum","wind_speed_10m_max"]}}
B["porte"]=B["accord"]>=.8 and all(B[f]["stable80"]>=.7 for f in ["d_erank","d_pr"])
# C transfer scalar lags
C={}
for name in ["solaire","climat","finance","hydrologie"]:
 p=ROOT/f"checkpoints/reel_tlog/donnees/serie_{name}.csv"
 rows=list(csv.DictReader(open(p))); x=np.array([float(r["valeur"]) for r in rows]); x=(x-x.mean())/x.std()
 lags=[0,1,2,3,6,12]; X=np.column_stack([x[12-l:len(x)-l] for l in lags])
 o=read(X,[f"retard{l}" for l in lags]); st=stability(X,o,rng)
 C[name]={"n":len(X),"accord":o["accord_familles"],
   **{f:{"delta":o["familles"][f]["delta"],"etiquette":o["familles"][f]["etiquette"],"stabilite":st[f]} for f in ["d_erank","d_pr"]}}
out={"protocole_sha256":"95a5ff4325f3f6dce3d748c3860fb90407774d431cb1d805a43a5dfcac257cd8",
 "A_faible_bruit":A,"A_records":recs,"B_era5":B,"B_records":Brecs,"C_transfert":C,
 "verdict_global_tenu":bool(A["porte"] and B["porte"])}
path=ROOT/"checkpoints/direction_rang_reel/resultats.json"; path.write_text(json.dumps(out,indent=2,ensure_ascii=False))
print(json.dumps({"A":A,"B":B,"C":C,"verdict":out["verdict_global_tenu"]},indent=2,ensure_ascii=False))
