import json, math, itertools, hashlib
from pathlib import Path
import numpy as np
from scipy.signal import lfilter

OUT=Path(__file__).parent
NS=[40,80,160,320,1280,5120]; REPS=160
SEL_TRANS=['mean','variance','correlation','frequency']
SEL_WIT=['ar','trend','sigmoid','periodic']
CONF_TRANS=['saturation']; CONF_WIT=['heteroscedastic']

def ar(rng,n,p,rho):
    e=rng.standard_normal((n,p))*math.sqrt(max(1e-9,1-rho*rho))
    return lfilter([1.0],[1.0,-rho],e,axis=0)

def generate(system,n,rng):
    p=8; t=np.arange(n); post=t>=n//2
    if system=='mean':
        x=ar(rng,n,p,.3); x[post]+=0.55
    elif system=='variance':
        x=ar(rng,n,p,.3); x*=np.where(post,1.35,0.70)[:,None]
    elif system=='correlation':
        z=ar(rng,n,p,.3); x=z.copy()
        for j in range(0,p,2):
            x[post,j+1]=0.75*z[post,j]+math.sqrt(1-.75**2)*z[post,j+1]
    elif system=='frequency':
        freq=np.where(post,.22,.08); phase=np.cumsum(freq)[:,None]+np.linspace(0,2.5,p)[None,:]
        x=0.85*np.sin(phase)+0.70*ar(rng,n,p,.2)
    elif system=='saturation':
        z=ar(rng,n,p,.35); x=z.copy(); x[post]=1.15*np.tanh(1.35*z[post])+0.25
    elif system=='ar':
        x=ar(rng,n,p,.6)
    elif system=='trend':
        x=ar(rng,n,p,.3)+np.linspace(-.55,.55,n)[:,None]*np.linspace(.7,1.2,p)[None,:]
    elif system=='sigmoid':
        x=ar(rng,n,p,.3)+(1.4/(1+np.exp(-(t/n-.5)/.12))-0.7)[:,None]
    elif system=='periodic':
        phase=.12*t[:,None]+np.linspace(0,2.5,p)[None,:]
        x=.85*np.sin(phase)+.70*ar(rng,n,p,.2)
    elif system=='heteroscedastic':
        sd=.85+.45*np.sin(4*np.pi*t/n)[:,None]
        x=ar(rng,n,p,.35)*sd
    else: raise ValueError(system)
    return x

def roll_mean(x,w=9):
    c=np.vstack([np.zeros((1,x.shape[1])),np.cumsum(x,axis=0)])
    idx=np.arange(len(x)); lo=np.maximum(0,idx-w+1)
    return (c[idx+1]-c[lo])/(idx-lo+1)[:,None]
def roll_sd(x,w=9):
    m=roll_mean(x,w); m2=roll_mean(x*x,w)
    return np.sqrt(np.maximum(m2-m*m,0))
def shift(x,k):
    y=np.empty_like(x); y[:k]=x[0]; y[k:]=x[:-k]; return y
def ema(x,a=.2):
    return lfilter([a],[1,-(1-a)],x,axis=0)

def derived(base):
    x,y=base[:,0:1],base[:,1:2]
    dx1=x-shift(x,1); dy1=y-shift(y,1); dx4=x-shift(x,4); dy4=y-shift(y,4)
    devx=x-roll_mean(x); devy=y-roll_mean(y)
    sdx=roll_sd(x); sdy=roll_sd(y)
    cols={
    'level':[x,y],
    'difference':[dx1,dy1,dx4,dy4,(x-shift(x,8))/8,(y-shift(y,8))/8,devx,devy],
    'volatility':[sdx,sdy,np.abs(dx1),np.abs(dy1)],
    'nonlinear':[x*x,y*y,np.abs(x),np.abs(y),x-ema(x),y-ema(y)],
    'cross':[x*y,x*dy1,y*dx1,dx1*dy1]}
    fams={k:np.hstack(v) for k,v in cols.items()}
    allx=np.hstack([fams[k] for k in ['level','difference','volatility','nonlinear','cross']])
    fam_id=[]
    for i,k in enumerate(['level','difference','volatility','nonlinear','cross']): fam_id += [i]*fams[k].shape[1]
    examples=np.hstack([x,y,dx1,dy1,devx,devy,sdx,sdy,x*y])
    ex_fam=np.array([0,0,1,1,2,2,3,3,4])
    dup=np.hstack([x,y,2*x,-y,x+y,x-y,.5*x+1.5*y,1.5*x-.5*y])
    return allx,np.array(fam_id),examples,ex_fam,dup

def zscore(x):
    sd=x.std(axis=0); sd[sd<1e-12]=1
    return (x-x.mean(axis=0))/sd

def t_profile(x):
    z=zscore(x); n=len(z)
    splits=np.unique(np.clip(np.round(np.linspace(.15,.85,71)*n).astype(int),5,n-5))
    c=np.vstack([np.zeros((1,z.shape[1])),np.cumsum(z,axis=0)])
    k=splits[:,None]
    m1=c[splits]/k; m2=(c[n]-c[splits])/(n-k)
    return splits,(m2-m1)/np.sqrt(1/k+1/(n-k))

def scan_from_profile(splits,prof,n,groups=None):
    if groups is None:
        agg=np.sqrt(np.mean(prof*prof,axis=1))
    else:
        vals=[]
        for g in sorted(set(groups.tolist())):
            vals.append(np.mean(prof[:,groups==g],axis=1))
        vals=np.array(vals).T
        agg=np.sqrt(np.mean(vals*vals,axis=1))
    i=np.argmax(agg)
    width=np.mean(agg>=.9*agg[i])*.70
    return float(agg[i]),float(splits[i]/n),float(width)

def auc(pos,neg):
    pos=np.asarray(pos); neg=np.asarray(neg)
    # rank method
    allv=np.concatenate([pos,neg]); order=np.argsort(allv,kind='mergesort')
    ranks=np.empty(len(allv),float); ranks[order]=np.arange(1,len(allv)+1)
    # average ties
    sv=allv[order]; i=0
    while i<len(sv):
        j=i
        while j+1<len(sv) and sv[j+1]==sv[i]: j+=1
        if j>i: ranks[order[i:j+1]]=ranks[order[i:j+1]].mean()
        i=j+1
    return float((ranks[:len(pos)].sum()-len(pos)*(len(pos)+1)/2)/(len(pos)*len(neg)))

def summaries(x):
    # pre/post samples, mean sd lag1 per flux
    out=[]
    for seg in [x[:len(x)//2],x[len(x)//2:]]:
        lag=np.array([np.corrcoef(seg[:-1,j],seg[1:,j])[0,1] if seg[:,j].std()>1e-12 else 0 for j in range(seg.shape[1])])
        out.append(np.concatenate([seg.mean(0),seg.std(0),np.nan_to_num(lag)]))
    return out

def logistic_cv(X,y,groups,seed=1):
    X=np.array(X,float); y=np.array(y,float); groups=np.array(groups)
    uniq=np.unique(groups); rng=np.random.default_rng(seed); rng.shuffle(uniq)
    folds=np.array_split(uniq,5); pred=np.zeros(len(y))
    for f in folds:
        te=np.isin(groups,f); tr=~te
        mu=X[tr].mean(0); sd=X[tr].std(0); sd[sd<1e-9]=1
        Xtr=np.hstack([np.ones((tr.sum(),1)),(X[tr]-mu)/sd]); Xte=np.hstack([np.ones((te.sum(),1)),(X[te]-mu)/sd])
        beta=np.zeros(Xtr.shape[1]); lam=2.0
        for _ in range(30):
            eta=np.clip(Xtr@beta,-30,30); p=1/(1+np.exp(-eta)); w=np.maximum(p*(1-p),1e-6)
            grad=Xtr.T@(y[tr]-p)-lam*np.r_[0,beta[1:]]
            H=(Xtr.T*w)@Xtr+lam*np.diag(np.r_[0,np.ones(len(beta)-1)])
            step=np.linalg.solve(H+1e-8*np.eye(len(beta)),grad); beta+=step
            if np.max(np.abs(step))<1e-7: break
        pred[te]=1/(1+np.exp(-np.clip(Xte@beta,-30,30)))
    eps=1e-9; ll=-np.mean(y*np.log(np.clip(pred,eps,1-eps))+(1-y)*np.log(np.clip(1-pred,eps,1)))
    return auc(pred[y==1],pred[y==0]),float(ll)

def corr_metrics(x):
    c=np.corrcoef(x,rowvar=False); c=np.nan_to_num(c)
    off=np.abs(c[np.triu_indices(c.shape[0],1)])
    ev=np.linalg.eigvalsh(c); ev=np.maximum(ev,0)
    deff=float(ev.sum()**2/np.sum(ev*ev)) if np.sum(ev*ev)>0 else 0
    return float(off.mean()),deff,float(np.max(ev)/max(np.min(ev[ev>1e-10]),1e-12)) if np.any(ev>1e-10) else float('inf')

records=[]; cond={}; corr_rec=[]; nested={}; ablation=[]; rotation=[]; zones=[]
# nested ordered derived indices excluding level first2
nested_ks=[0,2,4,6,10,14,18]
for phase,trans,wit,seed0 in [('selection',SEL_TRANS,SEL_WIT,2026122801),('confirmatoire',CONF_TRANS,CONF_WIT,2026122901)]:
    for system in trans+wit:
        is_trans=system in trans
        for n in NS:
            condX={'A':[],'C':[],'F':[],'E':[]}; condy=[]; condg=[]
            for rep in range(REPS):
                rng=np.random.default_rng(seed0+hash((phase,system,n,rep))%100000000)
                oracle=generate(system,n,rng); base=oracle[:,:2]
                allx,fam,examples,exfam,dup=derived(base)
                mats={'A':base,'B':allx,'C':allx,'D':dup,'E':oracle,'F':examples}
                groups={'C':fam,'F':exfam}
                profs={}
                for sname,mat in mats.items():
                    splits,prof=t_profile(mat); profs[sname]=(splits,prof)
                    score,loc,width=scan_from_profile(splits,prof,n,groups.get(sname))
                    records.append(dict(phase=phase,system=system,transition=is_trans,n=n,rep=rep,set=sname,score=score,loc=loc,width90=width))
                if rep<40:
                    for sname,mat in [('A',base),('B',allx),('F',examples),('D',dup),('E',oracle)]:
                        mr,deff,condn=corr_metrics(mat)
                        corr_rec.append(dict(phase=phase,system=system,transition=is_trans,n=n,rep=rep,set=sname,mean_abs_r=mr,d_eff=deff,cond=condn,tlog_like=(deff-4)*math.log(n)))
                if is_trans:
                    for sname,mat in [('A',base),('C',allx),('F',examples),('E',oracle)]:
                        ss=summaries(mat); condX[sname].extend(ss)
                    condy.extend([0,1]); condg.extend([rep,rep])
                if phase=='selection':
                    splits,prof=profs['B']
                    # order: base 2 then derived in constructed order
                    for k in nested_ks:
                        idx=list(range(2+k))
                        score,loc,width=scan_from_profile(splits,prof[:,idx],n)
                        nested.setdefault((n,k,is_trans),[]).append(score)
                if rep<80 and n in [80,320,1280]:
                    splits,prof=profs['C']
                    for g,gname in enumerate(['level','difference','volatility','nonlinear','cross']):
                        keep=fam!=g
                        score,loc,width=scan_from_profile(splits,prof[:,keep],n,fam[keep])
                        ablation.append(dict(phase=phase,system=system,transition=is_trans,n=n,rep=rep,removed=gname,score=score,loc=loc))
                if rep<60 and n in [80,320,1280]:
                    # rotation: sort by representative control, scan other fluxes
                    controls={'base_x':allx[:,0],'diff_x':allx[:,2],'vol_x':allx[:,10],'cross_xy':allx[:,-4]}
                    for cname,cv in controls.items():
                        order=np.argsort(cv); mat=allx[order]
                        splits,prof=t_profile(mat); score,loc,width=scan_from_profile(splits,prof,n,fam)
                        rotation.append(dict(phase=phase,system=system,transition=is_trans,n=n,rep=rep,control=cname,score=score,loc=loc))
                if is_trans and rep<10 and n in [80,320,1280]:
                    # circular block bootstrap location dispersion, descriptive
                    rngb=np.random.default_rng(seed0+rep+n); locs=[]; bl=max(5,n//20)
                    starts=np.arange(0,n,bl)
                    for b in range(30):
                        chosen=rngb.choice(starts,size=len(starts),replace=True)
                        idx=np.concatenate([(np.arange(s,s+bl)%n) for s in chosen])[:n]
                        splits,prof=t_profile(allx[idx]); score,loc,width=scan_from_profile(splits,prof,n,fam); locs.append(loc)
                    zones.append(dict(phase=phase,system=system,n=n,rep=rep,loc_sd=float(np.std(locs)),loc_iqr=float(np.percentile(locs,75)-np.percentile(locs,25))))
            if is_trans:
                # accumulate across transition systems per phase/n: store raw in cond dict lists
                key=(phase,n)
                if key not in cond: cond[key]={'X':{k:[] for k in condX},'y':[],'g':[]}
                offset=len(cond[key]['y'])//2
                for k in condX: cond[key]['X'][k].extend(condX[k])
                cond[key]['y'].extend(condy); cond[key]['g'].extend([g+offset for g in condg])

# thresholds selection witness q95 per n set
thresholds={}
for n in NS:
    for sname in 'ABCDEF':
        vals=[r['score'] for r in records if r['phase']=='selection' and not r['transition'] and r['n']==n and r['set']==sname]
        thresholds[(n,sname)]=float(np.percentile(vals,95))

summary={}
for phase in ['selection','confirmatoire']:
    summary[phase]={}
    for n in NS:
        summary[phase][str(n)]={}
        for sname in 'ABCDEF':
            tr=[r for r in records if r['phase']==phase and r['transition'] and r['n']==n and r['set']==sname]
            wi=[r for r in records if r['phase']==phase and not r['transition'] and r['n']==n and r['set']==sname]
            thr=thresholds[(n,sname)]
            summary[phase][str(n)][sname]=dict(
                auc_rank=auc([r['score'] for r in tr],[r['score'] for r in wi]),
                power=float(np.mean([r['score']>thr for r in tr])),
                false=float(np.mean([r['score']>thr for r in wi])),
                loc_mae_median=float(np.median([abs(r['loc']-.5) for r in tr])),
                loc_mae_mean=float(np.mean([abs(r['loc']-.5) for r in tr])),
                width90_median=float(np.median([r['width90'] for r in tr])),
                score_trans_median=float(np.median([r['score'] for r in tr])),
                score_wit_median=float(np.median([r['score'] for r in wi])),
                threshold_selection_q95=thr)

cond_out={}
for (phase,n),d in cond.items():
    cond_out[f'{phase}|{n}']={}
    for sname in ['A','C','F','E']:
        a,ll=logistic_cv(d['X'][sname],d['y'],d['g'],seed=n)
        cond_out[f'{phase}|{n}'][sname]=dict(auc=a,logloss=ll)
    for sname in ['C','F','E']:
        cond_out[f'{phase}|{n}'][sname]['delta_auc_vs_A']=cond_out[f'{phase}|{n}'][sname]['auc']-cond_out[f'{phase}|{n}']['A']['auc']
        cond_out[f'{phase}|{n}'][sname]['logloss_gain_vs_A']=cond_out[f'{phase}|{n}']['A']['logloss']-cond_out[f'{phase}|{n}'][sname]['logloss']

corr_out={}
for phase in ['selection','confirmatoire']:
    corr_out[phase]={}
    for n in NS:
        corr_out[phase][str(n)]={}
        for sname in ['A','B','F','D','E']:
            rr=[r for r in corr_rec if r['phase']==phase and r['n']==n and r['set']==sname]
            corr_out[phase][str(n)][sname]=dict(mean_abs_r=float(np.median([r['mean_abs_r'] for r in rr])),
                d_eff=float(np.median([r['d_eff'] for r in rr])),
                tlog_like_median=float(np.median([r['tlog_like'] for r in rr])),
                tlog_like_wit_median=float(np.median([r['tlog_like'] for r in rr if not r['transition']])))
nested_out={}
for n in NS:
    nested_out[str(n)]={}
    base_auc=auc(nested[(n,0,True)],nested[(n,0,False)])
    oracle_auc=summary['selection'][str(n)]['E']['auc_rank']
    for k in nested_ks:
        a=auc(nested[(n,k,True)],nested[(n,k,False)])
        nested_out[str(n)][str(k)]=dict(auc=a,gain_vs_base=a-base_auc,frac_oracle_gain=(a-base_auc)/(oracle_auc-base_auc) if oracle_auc>base_auc else None)
    need=[k for k in nested_ks if nested_out[str(n)][str(k)]['frac_oracle_gain'] is not None and nested_out[str(n)][str(k)]['frac_oracle_gain']>=.9]
    nested_out[str(n)]['k_for_90pct_oracle_gain']=min(need) if need else None

abl_out={}
for phase in ['selection','confirmatoire']:
    abl_out[phase]={}
    for n in [80,320,1280]:
        abl_out[phase][str(n)]={}
        full=[r for r in records if r['phase']==phase and r['n']==n and r['set']=='C' and r['rep']<80]
        abl_out[phase][str(n)]['full_auc']=auc([r['score'] for r in full if r['transition']],[r['score'] for r in full if not r['transition']])
        for gname in ['level','difference','volatility','nonlinear','cross']:
            rr=[r for r in ablation if r['phase']==phase and r['n']==n and r['removed']==gname]
            abl_out[phase][str(n)][gname]=auc([r['score'] for r in rr if r['transition']],[r['score'] for r in rr if not r['transition']])

rot_out={}
for phase in ['selection','confirmatoire']:
    rot_out[phase]={}
    for n in [80,320,1280]:
        rot_out[phase][str(n)]={}
        for cname in ['base_x','diff_x','vol_x','cross_xy']:
            rr=[r for r in rotation if r['phase']==phase and r['n']==n and r['control']==cname]
            rot_out[phase][str(n)][cname]=dict(auc=auc([r['score'] for r in rr if r['transition']],[r['score'] for r in rr if not r['transition']]),
                loc_sd_trans=float(np.std([r['loc'] for r in rr if r['transition']])),
                score_wit_median=float(np.median([r['score'] for r in rr if not r['transition']])))

zone_out={}
for phase in ['selection','confirmatoire']:
    zone_out[phase]={str(n):dict(loc_sd_median=float(np.median([z['loc_sd'] for z in zones if z['phase']==phase and z['n']==n])),
        loc_iqr_median=float(np.median([z['loc_iqr'] for z in zones if z['phase']==phase and z['n']==n]))) for n in [80,320,1280]}

# pooled confirmatoire short/long gates (score AUC pooled by n standardized? use mean per n as protocol pooled approx, also record counts)
def pooled(phase,ns,sname):
    # AUC within each n then weighted mean; power/false pooled counts; loc pooled median
    aucs=[]; powers=[]; falses=[]; locs=[]
    for n in ns:
        s=summary[phase][str(n)][sname]; aucs.append(s['auc_rank']); powers.append(s['power']); falses.append(s['false'])
        locs.extend([abs(r['loc']-.5) for r in records if r['phase']==phase and r['transition'] and r['n']==n and r['set']==sname])
    return dict(auc_mean=float(np.mean(aucs)),power_mean=float(np.mean(powers)),false_mean=float(np.mean(falses)),loc_mae_median=float(np.median(locs)))
gates={}
for sname in 'ABCDEF':
    gates[sname]=dict(short=pooled('confirmatoire',[40,80,160,320],sname),long=pooled('confirmatoire',[1280,5120],sname),
                      short_selection=pooled('selection',[40,80,160,320],sname),long_selection=pooled('selection',[1280,5120],sname))
cond_pooled={}
for phase,ns in [('confirmatoire',[40,80,160,320]),('confirmatoire_long',[1280,5120]),('selection',[40,80,160,320])]:
    ph='confirmatoire' if phase.startswith('confirmatoire') else phase
    cond_pooled[phase]={s:dict(delta_auc=float(np.mean([cond_out[f'{ph}|{n}'][s]['delta_auc_vs_A'] for n in ns])),
        logloss_gain=float(np.mean([cond_out[f'{ph}|{n}'][s]['logloss_gain_vs_A'] for n in ns]))) for s in ['C','F','E']}

out=dict(protocol_sha256=hashlib.sha256((OUT/'PROTOCOLE_GELE.md').read_bytes()).hexdigest(),
 summary=summary,conditional=cond_out,conditional_pooled=cond_pooled,correlation=corr_out,nested=nested_out,
 ablation=abl_out,rotation=rot_out,zones=zone_out,gates=gates,
 counts=dict(records=len(records),corr=len(corr_rec),ablation=len(ablation),rotation=len(rotation)))
(OUT/'resultats.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
print(json.dumps(dict(gates=gates,cond_pooled=cond_pooled,nested={n:nested_out[n]['k_for_90pct_oracle_gain'] for n in nested_out}),indent=2))
