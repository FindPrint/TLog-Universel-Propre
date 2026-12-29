import csv, json, pathlib, subprocess, sys, math
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent; ROOT=HERE.parent.parent
MONO=ROOT/"monolith/TLog_Universel_Propre.py"; DS=HERE/"UCI HAR Dataset"
TRAITS=["log_rms","log_line_length","spectral_entropy","band_ratio","hjorth_mobility","zero_cross_rate"]
FAM=[["log_rms","log_line_length"],["spectral_entropy","band_ratio"],["hjorth_mobility","zero_cross_rate"]]
def load(split):
    base=DS/split; sig=[]
    for ax in "xyz":
        sig.append(np.loadtxt(base/"Inertial Signals"/f"total_acc_{ax}_{split}.txt"))
    x=np.sqrt(sum(s*s for s in sig))
    y=np.loadtxt(base/f"y_{split}.txt").astype(int); subj=np.loadtxt(base/f"subject_{split}.txt").astype(int)
    return x,y,subj
def traits(x):
    d=np.diff(x,axis=1); dd=np.diff(d,axis=1)
    rms=np.sqrt((x*x).mean(1)); ll=np.abs(d).sum(1)
    spec=np.abs(np.fft.rfft(x-x.mean(1,keepdims=True),axis=1))**2; p=spec/spec.sum(1,keepdims=True)
    ent=-(p*np.log(p+1e-12)).sum(1)/math.log(p.shape[1])
    band=spec[:,3:13].sum(1)/spec.sum(1)
    mob=np.sqrt(dd.var(1)/np.maximum(d.var(1),1e-12))
    zc=(np.diff(np.sign(x-x.mean(1,keepdims=True)),axis=1)!=0).mean(1)
    return np.column_stack([np.log(rms),np.log(ll),ent,band,mob,zc])
def auc(s,y):
    pos=s[y==1];neg=s[y==0]; return float((pos[:,None]>neg).mean()+0.5*(pos[:,None]==neg).mean())
rows=[]
for split,bloc in [("train",0),("test",1)]:
    x,y,subj=load(split); T=traits(x); lab=(y<=3).astype(int)
    for i in range(len(y)): rows.append(dict(bloc=bloc,groupe=int(subj[i]),label=int(lab[i]),activite=int(y[i]),**{t:float(T[i,j]) for j,t in enumerate(TRAITS)}))
cal=[r for r in rows if r["bloc"]==0]; res=[r for r in rows if r["bloc"]==1]
# score gelé
score_traits=TRAITS[1:]; dirs={}; mus={}; sds={}
for t in score_traits:
    v=np.array([r[t] for r in cal]); lab=np.array([r["label"] for r in cal])
    dirs[t]=1 if auc(v,lab)>=0.5 else -1; mus[t]=v.mean(); sds[t]=v.std()
for r in rows: r["score"]=float(np.mean([dirs[t]*(r[t]-mus[t])/sds[t] for t in score_traits]))
with open(HERE/"fenetres.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["bloc","groupe","label","activite","score"]+TRAITS);w.writeheader();w.writerows(rows)
with open(HERE/"evaluation.csv","w",newline="") as f:
    w=csv.writer(f);w.writerow(["score","log_rms","label","groupe","bloc"])
    for r in rows:w.writerow([r["score"],r["log_rms"],r["label"],r["groupe"],r["bloc"]])
snap=cal[::4]
with open(HERE/"snapshots_calibration.csv","w",newline="") as f:
    w=csv.writer(f);w.writerow(TRAITS)
    for r in snap:w.writerow([r[t] for t in TRAITS])
with open(HERE/"dictionnaire_colonnes.csv","w",newline="") as f:
    w=csv.writer(f);w.writerow(["colonne","definition"])
    for c,d in [("bloc","0 train calibration 1 test reserve"),("groupe","sujet"),("label","1 marche 0 statique"),("score","moyenne z 5 traits hors baseline directions calibration"),("log_rms","baseline amplitude")]:w.writerow([c,d])
def run(cmd,out):
    p=subprocess.run(cmd,capture_output=True,text=True)
    pathlib.Path(str(out)+".stdout").write_text(p.stdout); pathlib.Path(str(out)+".stderr").write_text(p.stderr)
    return p.returncode
res_rot={}
for t in TRAITS:
    out=HERE/f"rotation_{t}.json"
    rc=run([sys.executable,str(MONO),"--rotation","--input",str(HERE/"snapshots_calibration.csv"),"--control",t,"--seed","20261229","--n-null","0","--n-boot","50","--families-json",json.dumps(FAM),"--politique-primaire","abstention","--output",str(out)],out)
    d=json.loads(out.read_text()) if out.exists() else {}
    res_rot[t]={"rc":rc,"selection_primaire":d.get("selection_primaire"),"maxsep_familles":((d.get("rotations_familles") or {}).get("par_controle") or {}).get(t,{}).get("maxsep")}
def evalrun(name,extra,inp="evaluation.csv"):
    out=HERE/f"{name}.json"; rc=run([sys.executable,str(MONO),"--evaluation-gardee","--enable-evaluation-gardee","--input",str(HERE/inp),"--score","score","--label","label","--bloc","bloc","--gain-min","0.03","--n-null","199","--seed","20261229","--output",str(out)]+extra,out)
    return rc,(json.loads(out.read_text()) if out.exists() else {})
rc_ev,ev=evalrun("evaluation_gardee",["--baseline","log_rms","--groupe","groupe"])
rc_nb,nb=evalrun("refus_sans_baseline",["--groupe","groupe"])
rc_ng,ng=evalrun("sans_groupe",["--baseline","log_rms"])
# fuite groupe: injecter lignes test sujet dans bloc0
leak=rows[:]; test_subj=res[0]["groupe"]
with open(HERE/"evaluation_fuite.csv","w",newline="") as f:
    w=csv.writer(f);w.writerow(["score","log_rms","label","groupe","bloc"])
    for r in rows:w.writerow([r["score"],r["log_rms"],r["label"],r["groupe"],0 if r["groupe"]==test_subj else r["bloc"]])
rc_fuite,fuite=evalrun("refus_fuite_groupe",["--baseline","log_rms","--groupe","groupe"],"evaluation_fuite.csv")
out={"n_cal":len(cal),"n_res":len(res),"sujets_cal":sorted(set(r["groupe"] for r in cal)),"sujets_res":sorted(set(r["groupe"] for r in res)),"directions":dirs,"rotation":res_rot,"evaluation_rc":rc_ev,"evaluation":ev,"refus_sans_baseline":nb.get("statut"),"sans_groupe_statut":ng.get("statut"),"sans_groupe":ng,"refus_fuite":fuite.get("statut")}
(HERE/"resultats.json").write_text(json.dumps(out,indent=1,ensure_ascii=False))
print(json.dumps({"n_cal":len(cal),"n_res":len(res),"rotation":{k:(v["selection_primaire"],v["maxsep_familles"]) for k,v in res_rot.items()},"evaluation":ev,"refus":[nb.get("statut"),ng.get("statut"),fuite.get("statut")]},indent=1,ensure_ascii=False)[:6000])
