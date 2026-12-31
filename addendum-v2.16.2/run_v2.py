#!/usr/bin/env python3
import importlib.util, json, math
import numpy as np
spec=importlib.util.spec_from_file_location("m","/home/hatch/workspace/user/files/Monolithe_2.16.1_Theoreme_TLog_1_7o04.py")
M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
rng=np.random.default_rng(20261230); out={}
def ising_vec(D,L,T,seed,sweeps):
 r=np.random.default_rng(seed); s=r.choice([-1.,1.],size=(L,)*D)
 grids=np.indices((L,)*D); parity=(grids.sum(axis=0)%2==0)
 for _ in range(sweeps):
  for par in (True,False):
   nb=np.zeros_like(s)
   for ax in range(D): nb+=np.roll(s,1,ax)+np.roll(s,-1,ax)
   dE=2*s*nb; acc=(dE<=0)|(r.random(s.shape)<np.exp(-np.maximum(dE,0)/T))
   s=np.where(acc&(parity==par),-s,s)
 return s
rows=[]  # D,b,u,bloc,traj
for D,L,Tc in [(2,32,2.269185),(3,16,4.5115),(4,8,6.680)]:
 for bloc,seeds in [(0,range(101,107)),(1,range(201,207))]:
  for seed in seeds:
   s=ising_vec(D,L,Tc,seed,800 if D<4 else 500)
   for bb in [1,2,4]:
    sh=[]
    for ax in range(D): sh+=[L//bb,bb]
    bm=s.reshape(sh).mean(axis=tuple(range(1,2*D,2)))
    rows.append([D,bb,float(np.var(bm)),bloc,D*1000+seed])
mat=np.array(rows,float); np.savetxt("sorties/ising_traj.csv",mat,delimiter=",",header="D,b,u,bloc,traj",comments="")
mA,mB=mat[:,3]==0,mat[:,3]==1
cal=M._calibrer_flot_bernoulli_A(mat[mA,0],mat[mA,1],mat[mA,2])
def evalB(cal,permD=None):
 yt,yp,yc=[],[],[]
 for traj in sorted(set(mat[mB,4])):
  sel=mB&(mat[:,4]==traj); o=np.argsort(mat[sel,1]); r=mat[sel][o]
  Duse=permD[r[0,0]] if permD else r[0,0]
  pred=M.flot_bernoulli_exact(r[1:,1],Duse,R=cal["R_appris_A"],s=cal["s_appris_A"],a=cal["a_appris_A"],u0=r[0,2],b0=r[0,1])
  yt.extend(np.log(r[1:,2])); yp.extend(np.log(np.maximum(pred,1e-300))); yc.extend([np.log(r[0,2])]*2)
 yt,yp,yc=map(np.array,(yt,yp,yc))
 mae=float(np.mean(np.abs(yt-yp))); maec=float(np.mean(np.abs(yt-yc)))
 r2=float(1-np.sum((yt-yp)**2)/np.sum((yt-yt.mean())**2))
 return mae,maec,r2
mae,maec,r2=evalB(cal)
# bootstrap trajectoires A
trajs=sorted(set(mat[mA,4])); boots=[]
for _ in range(100):
 pick=rng.choice(trajs,size=len(trajs),replace=True)
 rowsb=np.vstack([mat[mA][mat[mA,4]==t] for t in pick])
 if len(set(rowsb[:,0]))<3: continue
 try:
  c=M._calibrer_flot_bernoulli_A(rowsb[:,0],rowsb[:,1],rowsb[:,2])
  boots.append([c["R_appris_A"],c["s_appris_A"],c["a_appris_A"]])
 except Exception: pass
boots=np.array(boots); ic={k:[float(np.percentile(boots[:,i],2.5)),float(np.percentile(boots[:,i],97.5))] for i,k in enumerate(["R","s","a"])}
Ds=[2.,3.,4.]; mp=[]
for _ in range(200):
 p=rng.permutation(Ds)
 if list(p)==Ds: continue
 mp.append(evalB(cal,permD=dict(zip(Ds,p)))[0])
pval=float((1+sum(x<=mae for x in mp))/(1+len(mp)))
out["ising_v2"]={"calibration":{k:cal[k] for k in ["R_appris_A","s_appris_A","a_appris_A","rmse_ln_u_A"]},
 "mae_B":mae,"mae_const":maec,"reduction_mae":1-mae/maec,"R2_B":r2,
 "bootstrap_n":int(len(boots)),"IC95":ic,"IC95_R_largeur":ic["R"][1]-ic["R"][0],
 "permutation_p":pval,"mae_perm_mediane":float(np.median(mp)),
 "portes":{"R2>0.5":bool(r2>0.5),"red>=0.30":bool(1-mae/maec>=0.30),"p<0.05":bool(pval<0.05),"IC_R<2":bool(ic["R"][1]-ic["R"][0]<2)}}
out["ising_v2"]["toutes_portes"]=bool(all(out["ising_v2"]["portes"].values()))
print(json.dumps(out["ising_v2"],indent=1))
# prédiction dure
def feats(x):
 lag1=np.corrcoef(x[:-1],x[1:])[0,1]; d=np.diff(x)
 prof=np.array([np.std(x[len(x)//2:])/max(np.std(x[:len(x)//2]),1e-9),np.mean(np.abs(d))/max(np.std(x),1e-9),lag1,np.std(d)/max(np.std(x),1e-9),np.mean(x>np.median(x)),float(np.mean(np.diff(np.sign(d))!=0))])
 diff=prof-np.median(prof); rho=1-abs(np.mean(diff))/max(np.sqrt(np.mean(diff**2)),1e-12)
 opp=float(np.sum(diff>0)*np.sum(diff<0))/9
 return np.array([lag1,np.std(x)]),np.array([lag1,np.std(x),rho,opp])
def gen(kind,r,n=200):
 if kind==0:
  e=r.normal(size=n); x=np.zeros(n)
  for i in range(1,n): x[i]=0.85*x[i-1]+e[i]
  return x
 if kind==1:
  x=np.empty(n+200); x[0]=r.uniform(.1,.9)
  for i in range(1,len(x)): x[i]=3.9*x[i-1]*(1-x[i-1])
  return (x[200:]-.5)*2
 return np.sin(2*np.pi*np.arange(n)/r.uniform(20,80))+0.8*r.normal(size=n)
def run(seed0,nper=150):
 r=np.random.default_rng(seed0); Xb,Xt,y=[],[],[]
 for kind in range(3):
  for _ in range(nper):
   fb,ft=feats(gen(kind,r)); Xb.append(fb);Xt.append(ft);y.append(1 if kind==1 else 0)
 return np.array(Xb),np.array(Xt),np.array(y)
def auc(y,s):
 pos,neg=s[y==1],s[y==0]; return float(np.mean([np.mean(p>neg)+.5*np.mean(p==neg) for p in pos]))
def fit(X,y):
 X1=np.column_stack([np.ones(len(X)),X]); w=np.zeros(X1.shape[1])
 for _ in range(500):
  p=1/(1+np.exp(-X1@w)); w-=0.5*(X1.T@(p-y)/len(y)+1e-3*w)
 return w
def pred(X,w): return 1/(1+np.exp(-np.column_stack([np.ones(len(X)),X])@w))
Xb,Xt,y=run(777); Xb2,Xt2,y2=run(999)
res={}
for name,X,X2 in [("baseline",Xb,Xb2),("tension",Xt,Xt2)]:
 mu,sd=X.mean(0),X.std(0)+1e-9; w=fit((X-mu)/sd,y); p=pred((X2-mu)/sd,w)
 res[name]={"AUC":auc(y2,p),"exactitude":float(np.mean((p>.5)==y2))}
res["gain_AUC"]=res["tension"]["AUC"]-res["baseline"]["AUC"]
res["porte_gain_003"]=bool(res["gain_AUC"]>=0.03)
out["prediction_dure"]=res; print(json.dumps(res,indent=1))
json.dump(out,open("resultats_v2.json","w"),indent=1)
print("DONE")
