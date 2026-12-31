#!/usr/bin/env python3
import importlib.util,json,itertools
import numpy as np
spec=importlib.util.spec_from_file_location("m","/home/hatch/workspace/tlog-prive-niveau-superieur/checkpoints/retest_theoreme_2161/candidate/TLog_Universel_Propre_2.16.2_candidate.py")
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
out={}
# piste2
def feats(x):
 d=np.diff(x); lags=[np.corrcoef(x[:-k],x[k:])[0,1] for k in (1,2,5)]
 pat={}
 for t in zip(x[:-2],x[1:-1],x[2:]):
  k=tuple(np.argsort(t));pat[k]=pat.get(k,0)+1
 p=np.array(list(pat.values()),float);p/=p.sum(); pe=-np.sum(p*np.log(p))/np.log(6)
 prof=np.array([np.std(x[256:])/max(np.std(x[:256]),1e-9),np.mean(np.abs(d))/max(np.std(x),1e-9),lags[0],np.std(d)/max(np.std(x),1e-9),pe,float(np.mean(np.diff(np.sign(d))!=0))])
 diff=prof-np.median(prof);rho=1-abs(np.mean(diff))/max(np.sqrt(np.mean(diff**2)),1e-12)
 opp=float(np.sum(diff>0)*np.sum(diff<0))/9
 base=np.array([np.std(x),lags[0]]); return base,np.concatenate([base,lags[1:],[np.std(d)/max(np.std(x),1e-9),pe,rho,opp]])
def gen(seed):
 r=np.random.default_rng(seed);phi=r.uniform(.3,.85);x=np.zeros(512);v=0.
 phis=[]
 for i in range(512):
  phi=np.clip(phi+r.normal(0,.01),.1,.97);v=phi*v+r.normal()*np.sqrt(max(1-phi*phi,.01));x[i]=v
 fut=[]
 for i in range(500):
  phi=np.clip(phi+r.normal(0,.01),.1,.97);fut.append(phi)
 return x,int(max(fut)>.92)
def dataset(seeds):
 Xb,Xt,y=[],[],[]
 for s in seeds:
  x,l=gen(s);b,t=feats(x);Xb.append(b);Xt.append(t);y.append(l)
 return np.array(Xb),np.array(Xt),np.array(y)
def auc(y,s):
 pos,neg=s[y==1],s[y==0];return float(np.mean([np.mean(p>neg)+.5*np.mean(p==neg) for p in pos]))
def fitpred(X,y,X2):
 mu,sd=X.mean(0),X.std(0)+1e-9;X=(X-mu)/sd;X2=(X2-mu)/sd
 X1=np.column_stack([np.ones(len(X)),X]);w=np.zeros(X1.shape[1])
 for _ in range(800):
  p=1/(1+np.exp(-X1@w));w-=.5*(X1.T@(p-y)/len(y)+1e-3*w)
 return 1/(1+np.exp(-np.column_stack([np.ones(len(X2)),X2])@w))
Xb,Xt,y=dataset(range(31001,31401));Xb2,Xt2,y2=dataset(range(32001,32401))
ab=auc(y2,fitpred(Xb,y,Xb2));at=auc(y2,fitpred(Xt,y,Xt2))
out["piste2_prediction"]={"n_train":len(y),"n_test":len(y2),"positifs_train":int(y.sum()),"positifs_test":int(y2.sum()),"AUC_baseline":ab,"AUC_tension":at,"gain":at-ab,"sans_plafond":bool(ab<.97),"porte_gain_003":bool(at-ab>=.03 and ab<.97)}
print(out["piste2_prediction"])
# piste3
def ising(D,L,T,seed,sweeps):
 r=np.random.default_rng(seed);s=r.choice([-1.,1.],size=(L,)*D)
 grids=np.indices((L,)*D);parity=(grids.sum(axis=0)%2==0)
 for _ in range(sweeps):
  for par in (True,False):
   nb=np.zeros_like(s)
   for ax in range(D):nb+=np.roll(s,1,ax)+np.roll(s,-1,ax)
   dE=2*s*nb;acc=(dE<=0)|(r.random(s.shape)<np.exp(-np.maximum(dE,0)/T))
   s=np.where(acc&(parity==par),-s,s)
 return s
rows=[]
for D,L,Tc in [(2,32,2.269185),(3,16,4.5115),(4,8,6.680)]:
 for bloc,seeds in [(0,range(301,309)),(1,range(401,409))]:
  for seed in seeds:
   s=ising(D,L,Tc,seed,800 if D<4 else 500)
   for bb in [1,2,4]:
    sh=[]
    for ax in range(D):sh+=[L//bb,bb]
    bm=s.reshape(sh).mean(axis=tuple(range(1,2*D,2)))
    rows.append([D,bb,float(np.mean(bm**2)),bloc,D*10000+seed])
mat=np.array(rows,float);np.savetxt("traj_m2.csv",mat,delimiter=",",header="D,b,u,bloc,traj",comments="")
mA,mB=mat[:,3]==0,mat[:,3]==1
cal=M._calibrer_flot_bernoulli_A(mat[mA,0],mat[mA,1],mat[mA,2])
def evalB(cal,perm=None):
 yt,yp,yc=[],[],[]
 for traj in sorted(set(mat[mB,4])):
  sel=mB&(mat[:,4]==traj);r=mat[sel][np.argsort(mat[sel,1])]
  Du=perm[r[0,0]] if perm else r[0,0]
  pred=M.flot_bernoulli_exact(r[1:,1],Du,R=cal["R_appris_A"],s=cal["s_appris_A"],a=cal["a_appris_A"],u0=r[0,2],b0=r[0,1])
  yt.extend(np.log(r[1:,2]));yp.extend(np.log(np.maximum(pred,1e-300)));yc.extend([np.log(r[0,2])]*2)
 yt,yp,yc=map(np.array,(yt,yp,yc));mae=float(np.mean(np.abs(yt-yp)));mc=float(np.mean(np.abs(yt-yc)))
 return mae,mc,float(1-np.sum((yt-yp)**2)/np.sum((yt-yt.mean())**2))
mae,mc,r2=evalB(cal);rng=np.random.default_rng(20261231);trajs=sorted(set(mat[mA,4]));boots=[]
for _ in range(200):
 pick=rng.choice(trajs,size=len(trajs),replace=True);rb=np.vstack([mat[mA][mat[mA,4]==t] for t in pick])
 if len(set(rb[:,0]))<3:continue
 try:
  c=M._calibrer_flot_bernoulli_A(rb[:,0],rb[:,1],rb[:,2]);boots.append([c["R_appris_A"],c["s_appris_A"],c["a_appris_A"]])
 except Exception:pass
boots=np.array(boots);ic={k:[float(np.percentile(boots[:,i],2.5)),float(np.percentile(boots[:,i],97.5))] for i,k in enumerate(["R","s","a"])}
Ds=[2.,3.,4.];mp=[]
for p in itertools.permutations(Ds):
 if list(p)!=Ds:mp.append(evalB(cal,dict(zip(Ds,p)))[0])
# permutation exacte 5 non-identité + identité
pval=float((1+sum(x<=mae for x in mp))/(1+len(mp)))
portes={"R2>0.5":bool(r2>.5),"red>=0.30":bool(1-mae/mc>=.3),"p<0.05":bool(pval<.05),"IC_R<2":bool(ic["R"][1]-ic["R"][0]<2),"a_IC_bas>0.01":bool(ic["a"][0]>.01)}
out["piste3_flot_m2"]={"calibration":{k:cal[k] for k in ["R_appris_A","s_appris_A","a_appris_A","rmse_ln_u_A"]},"mae_B":mae,"mae_const":mc,"reduction_mae":1-mae/mc,"R2_B":r2,"bootstrap_n":int(len(boots)),"IC95":ic,"permutation_p_exacte":pval,"portes":portes,"toutes_portes":bool(all(portes.values()))}
print(json.dumps(out["piste3_flot_m2"],indent=1))
json.dump(out,open("resultats_pistes23.json","w"),indent=1);print("DONE")
