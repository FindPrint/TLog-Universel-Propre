import json,math,zlib,time
from pathlib import Path
import numpy as np
OUT=Path(__file__).parent
src=(OUT.parent/'flux_derives_court'/'run_flux_derives.py').read_text().split('records=[]')[0]
exec(src,globals())
NS=[80,320,1280,5120]; B=49
EX_IDX=[0,1,2,3,8,9,10,11,16]
_,FAM,_,EXFAM,_=derived(np.random.default_rng(0).standard_normal((50,2)))
_Q={}
def residualize(x):
 n=len(x)
 if n not in _Q:
  u=np.linspace(0,1,n); Bm=np.column_stack([np.ones(n),u,u*u,np.sin(2*np.pi*u),np.cos(2*np.pi*u),np.sin(4*np.pi*u),np.cos(4*np.pi*u)])
  _Q[n],_=np.linalg.qr(Bm)
 Q=_Q[n]; return x-Q@(Q.T@x)
def scores_all(base):
 allx,fam,ex,exfam,dup=derived(base); n=len(base); out={}
 splits,prof=t_profile(residualize(allx))
 for name,idx,g in [('A',[0,1],None),('F',EX_IDX,exfam),('C',list(range(allx.shape[1])),fam)]:
  s,loc,w=scan_from_profile(splits,prof[:,idx],n,g); out[name]=(s,loc)
 return out
def states(n,rng,pstay_pre,pstay_post=None):
 st=np.zeros(n,int)
 for i in range(1,n):
  p=pstay_pre if (pstay_post is None or i<n//2) else pstay_post
  st[i]=st[i-1] if rng.random()<p else 1-st[i-1]
 return st
def gen(system,n,rng):
 p=2; post=np.arange(n)>=n//2
 if system=='markov_dwell98':
  st=states(n,rng,.98); mu=np.where(st==1,.8,-.8)
  return mu[:,None]*[1.,.75]+.65*rng.standard_normal((n,p))
 if system=='markov_var':
  st=states(n,rng,.97); sd=np.where(st==1,1.4,.5)
  return sd[:,None]*rng.standard_normal((n,p))
 if system=='regime_ar':
  st=states(n,rng,.97); x=np.zeros((n,p)); e=rng.standard_normal((n,p))
  for i in range(1,n):
   rho=.85 if st[i] else .1; x[i]=rho*x[i-1]+math.sqrt(1-rho*rho)*e[i]+(.5 if st[i] else -.5)
  return x
 if system=='regime_mean_shift':
  st=states(n,rng,.97); mu=np.where(st==1,.8,-.8)+np.where(post,1.0,0.)
  return mu[:,None]*[1.,.75]+.65*rng.standard_normal((n,p))
 if system=='dwell_change':
  st=states(n,rng,.90,.9875); mu=np.where(st==1,.8,-.8)
  return mu[:,None]*[1.,.75]+.65*rng.standard_normal((n,p))
 if system=='level_shift_persist':
  st=states(n,rng,.97); mu=np.where(st==1,.6,-.6)+np.where(post,1.2,0.)
  return mu[:,None]*[1.,.75]+.65*rng.standard_normal((n,p))
 raise ValueError(system)
def block_null(base,rng,L):
 n=len(base); starts=rng.integers(0,n,size=math.ceil(n/L))
 idx=np.concatenate([(np.arange(s,s+L)%n) for s in starts])[:n]; return base[idx]
TRANS=['regime_mean_shift','dwell_change','level_shift_persist']
WIT=['markov_dwell98','markov_var','regime_ar']
def seed_for(s0,system,n,rep): return s0+zlib.crc32(f'{system}|{n}|{rep}'.encode())%100000000
def eval_task(args):
 system,n=args; rows=[]; reps=60 if n<=320 else (40 if n==1280 else 30)
 for rep in range(reps):
  rng=np.random.default_rng(seed_for(2026122901,system,n,rep)); base=gen(system,n,rng); obs=scores_all(base)
  nulls={'Np':{s:[] for s in 'AFC'},'Nold':{s:[] for s in 'AFC'}}
  for b in range(B):
   for meth,L in [('Np',max(25,n//4)),('Nold',max(4,round(n**(1/3))))]:
    rb=np.random.default_rng(seed_for(2026123001,system,n,rep*1000+b)+(0 if meth=='Np' else 500000))
    sc=scores_all(block_null(base,rb,L))
    for s in 'AFC': nulls[meth][s].append(sc[s][0])
  for s in 'AFC':
   row=dict(system=system,transition=system in TRANS,n=n,rep=rep,set=s,score=obs[s][0],loc=obs[s][1],abstain_undeclared=True)
   for meth in ['Np','Nold']:
    ns=np.array(nulls[meth][s]); iqr=np.percentile(ns,75)-np.percentile(ns,25)
    row[f'p_{meth}']=float((1+np.sum(ns>=obs[s][0]))/(B+1))
    row[f'z_{meth}']=float((obs[s][0]-np.median(ns))/max(iqr,1e-12))
   rows.append(row)
 print(system,n,'done',flush=True); return rows
def auc(pos,neg):
 pos=np.array(pos); neg=np.array(neg)
 return float((np.sum(pos[:,None]>neg[None,:])+.5*np.sum(pos[:,None]==neg[None,:]))/(len(pos)*len(neg)))
if __name__=='__main__':
 from multiprocessing import Pool; t0=time.time()
 tasks=[(s,n) for s in TRANS+WIT for n in NS]
 with Pool(2) as pool: parts=pool.map(eval_task,tasks)
 rec=[r for part in parts for r in part]
 res={'elapsed_s':round(time.time()-t0,1),'records':len(rec)}
 for band,ns in [('court',[80,320]),('long',[1280,5120])]:
  res[band]={}
  for s in 'AFC':
   wit=[r for r in rec if not r['transition'] and r['n'] in ns and r['set']==s]
   tra=[r for r in rec if r['transition'] and r['n'] in ns and r['set']==s]
   res[band][s]=dict(false_Np=float(np.mean([r['p_Np']<=.05 for r in wit])),
    false_Nold=float(np.mean([r['p_Nold']<=.05 for r in wit])),
    power_Np=float(np.mean([r['p_Np']<=.05 for r in tra])),
    auc_z_Np=auc([r['z_Np'] for r in tra],[r['z_Np'] for r in wit]),
    loc_med=float(np.median([abs(r['loc']-.5) for r in tra])),
    false_by_wit={w:float(np.mean([r['p_Np']<=.05 for r in wit if r['system']==w])) for w in WIT},
    power_by_trans={w:float(np.mean([r['p_Np']<=.05 for r in tra if r['system']==w])) for w in TRANS})
 res['abstention']=float(np.mean([r['abstain_undeclared'] for r in rec]))
 (OUT/'resultats.json').write_text(json.dumps(res,indent=1))
 (OUT/'records.json').write_text(json.dumps(rec))
 print(json.dumps(res,indent=1))
