#!/usr/bin/env python3
import importlib.util, json, os
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
spec=importlib.util.spec_from_file_location("m","/home/hatch/workspace/tlog-prive-niveau-superieur/monolith/TLog_Universel_Propre.py")
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
out={}

# ---------- Piste B prédiction couplage bivarié ----------
def feats2(X):
    x,y=X[:,0],X[:,1]; d=np.diff(x)
    def lag(a,b,k):
        return float(np.corrcoef(a[:-k] if k else a, b[k:] if k else b)[0,1])
    lags=[lag(x,x,k) for k in (1,2,5)]
    pat={}
    for t in zip(x[:-2],x[1:-1],x[2:]):
        k=tuple(np.argsort(t));pat[k]=pat.get(k,0)+1
    p=np.array(list(pat.values()),float);p/=p.sum();pe=-np.sum(p*np.log(p))/np.log(6)
    prof=np.array([np.std(x[256:])/max(np.std(x[:256]),1e-9),np.mean(np.abs(d))/max(np.std(x),1e-9),
                   lags[0],np.std(d)/max(np.std(x),1e-9),pe,float(np.mean(np.diff(np.sign(d))!=0))])
    diff=prof-np.median(prof);rho=1-abs(np.mean(diff))/max(np.sqrt(np.mean(diff**2)),1e-12)
    opp=float(np.sum(diff>0)*np.sum(diff<0))/9
    base=np.array([np.std(x),lag(x,x,1),np.std(y),lag(y,y,1),lag(x,y,0),lag(x,y,1),lag(x,y,5)])
    tens=np.concatenate([base,[lags[1],lags[2],
                                np.std(d)/max(np.std(x),1e-9),pe,rho,opp]])
    return base,tens
def gen2(seed):
    r=np.random.default_rng(seed);rho=r.uniform(.1,.7);phi=.6
    X=np.zeros((512,2));v=np.zeros(2)
    for i in range(512):
        rho=np.clip(rho+r.normal(0,.01),0,.95)
        e=r.normal(size=2);e[1]=rho*e[0]+np.sqrt(max(1-rho*rho,1e-6))*e[1]
        v=phi*v+e*np.sqrt(1-phi*phi);X[i]=v
    fut=[]
    for i in range(500):
        rho=np.clip(rho+r.normal(0,.01),0,.95);fut.append(rho)
    return X,int(max(fut)>.85)
def dataset2(seeds):
    Xb,Xt,y=[],[],[]
    for s in seeds:
        X,l=gen2(s);b,t=feats2(X);Xb.append(b);Xt.append(t);y.append(l)
    return np.array(Xb),np.array(Xt),np.array(y)
def auc(y,s):
    pos,neg=s[y==1],s[y==0]
    return float(np.mean([np.mean(p>neg)+.5*np.mean(p==neg) for p in pos]))
def fitpred(X,y,X2):
    mu,sd=X.mean(0),X.std(0)+1e-9;X=(X-mu)/sd;X2=(X2-mu)/sd
    X1=np.column_stack([np.ones(len(X)),X]);w=np.zeros(X1.shape[1])
    for _ in range(800):
        p=1/(1+np.exp(-X1@w));w-=.5*(X1.T@(p-y)/len(y)+1e-3*w)
    return 1/(1+np.exp(-np.column_stack([np.ones(len(X2)),X2])@w))
Xb,Xt,y=dataset2(range(43001,43401));Xb2,Xt2,y2=dataset2(range(44001,44401))
ab=auc(y2,fitpred(Xb,y,Xb2));at=auc(y2,fitpred(Xt,y,Xt2))
out["suite2_prediction_baseline_forte"]={"n_train":len(y),"n_test":len(y2),
 "positifs_train":int(y.sum()),"positifs_test":int(y2.sum()),
 "AUC_baseline":ab,"AUC_tension":at,"gain":at-ab,"sans_plafond":bool(ab<.97),
 "porte_tenue":bool(at-ab>=.03 and ab<.97)}
print(out["suite2_prediction_baseline_forte"],flush=True)

# ---------- Piste A permutation D ----------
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
for D,L,Tc in [(2,12,2.269185),(3,12,4.5115),(4,12,6.680),(5,12,8.778)]:
    for bloc,seeds in [(0,range(701,707)),(1,range(801,807))]:
        for seed in seeds:
            s=ising(D,L,Tc,seed,300)
            for bb in [1,2,3,4]:
                sh=[]
                for ax in range(D):sh+=[L//bb,bb]
                bm=s.reshape(sh).mean(axis=tuple(range(1,2*D,2)))
                rows.append([D,bb,float(np.mean(bm**2)),float(np.mean(np.abs(bm))),bloc,D*10000+seed])
            print("ising",D,bloc,seed,flush=True)
mat=np.array(rows,float)
np.savetxt("traj_observables.csv",mat,delimiter=",",header="D,b,u,v,bloc,traj",comments="")
mA,mB=mat[:,4]==0,mat[:,4]==1

def analyse(col):
    cal=M._calibrer_flot_bernoulli_A(mat[mA,0],mat[mA,1],mat[mA,col])
    def evalB(c):
        yt,yp,yc=[],[],[]
        for traj in sorted(set(mat[mB,5])):
            sel=mB&(mat[:,5]==traj);r=mat[sel][np.argsort(mat[sel,1])]
            pred=M.flot_bernoulli_exact(r[1:,1],r[0,0],R=c["R_appris_A"],s=c["s_appris_A"],
                                         a=c["a_appris_A"],u0=r[0,col],b0=r[0,1])
            yt.extend(np.log(r[1:,col]));yp.extend(np.log(np.maximum(pred,1e-300)))
            yc.extend([np.log(r[0,col])]*(len(r)-1))
        yt,yp,yc=map(np.array,(yt,yp,yc))
        return float(np.mean(np.abs(yt-yp))),float(np.mean(np.abs(yt-yc))),float(1-np.sum((yt-yp)**2)/np.sum((yt-yt.mean())**2))
    mae,mc,r2=evalB(cal)
    # permutation trajectoire des étiquettes D en A
    trajsA=sorted(set(mat[mA,5]));Dtraj=np.array([mat[mA&(mat[:,5]==t),0][0] for t in trajsA])
    rng=np.random.default_rng(20270111);cnt=0;nperm=499;ok=0
    for _ in range(nperm):
        perm=rng.permutation(Dtraj);Dperm=mat[mA,0].copy()
        for t,dp in zip(trajsA,perm):Dperm[mat[mA,5]==t]=dp
        try:
            c=M._calibrer_flot_bernoulli_A(Dperm,mat[mA,1],mat[mA,col])
            if evalB(c)[0]<=mae:cnt+=1
            ok+=1
        except Exception:pass
    pval=(1+cnt)/(1+ok)
    # bootstrap stratifié par D
    rng=np.random.default_rng(20270112);boots=[]
    for _ in range(200):
        parts=[]
        for D in (2.,3.,4.,5.):
            tt=[t for t in trajsA if mat[mA&(mat[:,5]==t),0][0]==D]
            pick=rng.choice(tt,size=len(tt),replace=True)
            parts.append(np.vstack([mat[mA][mat[mA,5]==t] for t in pick]))
        rb=np.vstack(parts)
        try:
            c=M._calibrer_flot_bernoulli_A(rb[:,0],rb[:,1],rb[:,col])
            boots.append([c["R_appris_A"],c["s_appris_A"],c["a_appris_A"]])
        except Exception:pass
    boots=np.array(boots)
    ic={k:[float(np.percentile(boots[:,i],2.5)),float(np.percentile(boots[:,i],97.5))]
        for i,k in enumerate(["R","s","a"])}
    portes={"R2>0.5":bool(r2>.5),"red>=0.30":bool(1-mae/mc>=.3),"p<0.05":bool(pval<.05),
            "IC_R<2":bool(ic["R"][1]-ic["R"][0]<2),"a_IC_bas>0.01":bool(ic["a"][0]>.01)}
    return {"calibration":{k:cal[k] for k in ["R_appris_A","s_appris_A","a_appris_A","rmse_ln_u_A"]},
            "mae_B":mae,"mae_const":mc,"reduction_mae":1-mae/mc,"R2_B":r2,
            "permutation_p":pval,"permutations_ok":ok,"bootstrap_n":int(len(boots)),
            "IC95":ic,"portes":portes,"toutes_portes":bool(all(portes.values()))}

out["suite1_flot_v_primaire"]=analyse(3)
print(json.dumps(out["suite1_flot_v_primaire"],indent=1),flush=True)
out["suite1_flot_u_descriptif"]=analyse(2)
print(json.dumps(out["suite1_flot_u_descriptif"],indent=1),flush=True)
json.dump(out,open("resultats.json","w"),indent=1)
print("DONE")
