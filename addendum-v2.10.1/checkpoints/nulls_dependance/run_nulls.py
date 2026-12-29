import json, math, hashlib, zlib, time
from pathlib import Path
import numpy as np
from scipy.signal import lfilter
OUT = Path(__file__).parent
src = (OUT.parent/'flux_derives_court'/'run_flux_derives.py').read_text().split('records=[]')[0]
exec(src, globals())
NS = [40,80,160,320,1280,5120]
B = 49
EX_IDX = [0,1,2,3,8,9,10,11,16]  # examples subset of allx
_, FAM, _, EXFAM, _ = derived(np.random.default_rng(0).standard_normal((50,2)))
_Q = {}
def residualize(x):
    n=len(x)
    if n not in _Q:
        u=np.linspace(0,1,n)
        Bm=np.column_stack([np.ones(n),u,u*u,np.sin(2*np.pi*u),np.cos(2*np.pi*u),np.sin(4*np.pi*u),np.cos(4*np.pi*u)])
        _Q[n],_=np.linalg.qr(Bm)
    Q=_Q[n]; return x-Q@(Q.T@x)

def scores_all(base):
    """A/F/C scores+loc from one derivation/profile; column subsets, identical math."""
    allx,fam,examples,exfam,dup = derived(base)
    n=len(base); out={}
    splits,prof=t_profile(residualize(allx))
    for name,idx,groups in [('A',[0,1],None),('F',EX_IDX,exfam),('C',list(range(allx.shape[1])),fam)]:
        s,loc,w=scan_from_profile(splits,prof[:,idx],n,groups)
        out[name]=(s,loc)
    return out

def gen(system,n,rng):
    p=2; t=np.arange(n); post=t>=n//2
    if system=='skew_change':
        x=ar(rng,n,p,.3); e=rng.standard_normal((n,p))
        # post: centered exponential mixture, mean/var matched approx
        ex=rng.exponential(1.0,(n,p))-1.0
        x[post]=0.55*x[post]+0.85*ex[post]; return x
    if system=='lag_change':
        x=np.zeros((n,p)); e=rng.standard_normal((n,p))
        rho=np.where(post,.75,.15)
        for i in range(1,n): x[i]=rho[i]*x[i-1]+math.sqrt(max(.05,1-rho[i]**2))*e[i]
        return x
    if system=='seasonal_amp':
        amp=np.where(post,1.0,.2)
        return ar(rng,n,p,.3)+amp[:,None]*np.sin(2*np.pi*t/24)[:,None]*np.array([1.,.7])[None,:]
    if system=='vol_break':
        x=np.zeros((n,p)); s2=np.ones(p); scale=np.where(post,1.4,.7)
        for i in range(n):
            e=rng.standard_normal(p); x[i]=scale[i]*np.sqrt(s2)*e
            s2=.08+.12*(x[i]/scale[i])**2+.80*s2
        return x
    if system=='ar2_osc':
        x=np.zeros((n,p)); e=rng.standard_normal((n,p))
        for i in range(2,n): x[i]=1.35*x[i-1]-.62*x[i-2]+.55*e[i]
        return x
    if system=='markov_switch':
        state=np.zeros(n,int)
        for i in range(1,n): state[i]=state[i-1] if rng.random()<.96 else 1-state[i-1]
        mu=np.where(state==1,.8,-.8)
        return mu[:,None]*np.array([1.,.75])[None,:]+.65*rng.standard_normal((n,p))
    if system=='stochvol':
        h=np.zeros(n); e=rng.standard_normal(n)
        for i in range(1,n): h[i]=.94*h[i-1]+.45*e[i]
        return np.exp(h/2)[:,None]*rng.standard_normal((n,p))
    if system=='garch2':
        x=np.zeros((n,p)); s2=np.ones(p)
        for i in range(n):
            e=rng.standard_normal(p); x[i]=np.sqrt(s2)*e; s2=.04+.08*x[i]**2+.88*s2
        return x
    if system in ('longmem2','frac_noise'):
        d=.45 if system=='longmem2' else .30
        f=np.fft.rfftfreq(n); f[0]=f[1]
        spec=(f**-d)[:,None]*(rng.standard_normal((len(f),p))+1j*rng.standard_normal((len(f),p)))
        return zscore(np.fft.irfft(spec,n=n,axis=0))
    return generate(system,n,rng)[:,:2]

def block_null(base,rng,classe):
    n=len(base)
    L={'courte':max(4,round(n**(1/3))),'volatilite':max(10,round(n/20)),'longue':max(20,round(n/8))}[classe]
    starts=rng.integers(0,n,size=math.ceil(n/L))
    idx=np.concatenate([(np.arange(s,s+L)%n) for s in starts])[:n]
    return base[idx]

def iaaft_null(base,rng):
    n,p=base.shape
    F=np.fft.rfft(base,axis=0); amp=np.abs(F)
    theta=rng.uniform(0,2*np.pi,len(F)); theta[0]=0
    if n%2==0: theta[-1]=0
    y=np.fft.irfft(F*np.exp(1j*theta)[:,None],n=n,axis=0)
    sorted_base=np.sort(base,axis=0)
    for _ in range(3):
        ranks=np.argsort(np.argsort(y,axis=0),axis=0)
        y=np.take_along_axis(sorted_base,ranks,axis=0)
        Fy=np.fft.rfft(y,axis=0)
        y=np.fft.irfft(amp*np.exp(1j*np.angle(Fy)),n=n,axis=0)
    ranks=np.argsort(np.argsort(y,axis=0),axis=0)
    return np.take_along_axis(sorted_base,ranks,axis=0)

TRANS={'skew_change':'courte','lag_change':'courte','seasonal_amp':'courte','vol_break':'volatilite'}
WIT={'ar2_osc':'courte','markov_switch':'courte','stochvol':'volatilite','garch2':'volatilite',
     'longmem2':'longue','frac_noise':'longue'}

def seed_for(seed0,system,n,rep):
    return seed0+zlib.crc32(f'{system}|{n}|{rep}'.encode())%100000000

# N0 calibration thresholds q95 by n, known witnesses
cal={n:{s:[] for s in 'AFC'} for n in NS}
for system in ['ar','trend','sigmoid','periodic']:
    for n in NS:
        for rep in range(160):
            rng=np.random.default_rng(seed_for(2026125001,system,n,rep))
            base=generate(system,n,rng)[:,:2]
            sc=scores_all(base)
            for s in 'AFC': cal[n][s].append(sc[s][0])
thr={(n,s):float(np.percentile(cal[n][s],95)) for n in NS for s in 'AFC'}
print('calibration done',flush=True)

def eval_task(args):
    system,classe,n=args; transition=system in TRANS; rows=[]
    reps=80 if n<=320 else 40
    for rep in range(reps):
        rng=np.random.default_rng(seed_for(2026125101,system,n,rep))
        base=gen(system,n,rng)
        obs=scores_all(base)
        allx,fam,examples,exfam,dup=derived(base)
        warn={}
        for sname,mat,groups in [('F',examples,exfam),('C',allx,fam),('D',dup,np.zeros(8,int))]:
            mr,deff,_=corr_metrics(mat); nf=len(set(groups.tolist()))
            warn[sname]=bool(deff<3 or mr>.75 or nf<3)
        null_scores={'N1':{s:[] for s in 'AFC'},'N2':{s:[] for s in 'AFC'}}
        for b in range(B):
            for meth,fn in [('N1',lambda r: block_null(base,r,classe)),('N2',lambda r: iaaft_null(base,r))]:
                rngb=np.random.default_rng(seed_for(2026125201,system,n,rep*1000+b)+(0 if meth=='N1' else 500000))
                sc=scores_all(fn(rngb))
                for s in 'AFC': null_scores[meth][s].append(sc[s][0])
        for s in 'AFC':
            row=dict(system=system,classe=classe,transition=transition,n=n,rep=rep,set=s,
                     score=obs[s][0],loc=obs[s][1],alert_N0=bool(obs[s][0]>thr[(n,s)]),
                     warn=warn.get(s),warn_D=warn['D'],abstain_undeclared=True)
            for meth in ['N1','N2']:
                ns=np.array(null_scores[meth][s])
                row[f'p_{meth}']=float((1+np.sum(ns>=obs[s][0]))/(B+1))
                row[f'ratio_{meth}']=float(obs[s][0]/max(np.median(ns),1e-12))
            meth3='N2' if classe=='longue' else 'N1'
            row['p_N3']=row[f'p_{meth3}']; row['ratio_N3']=row[f'ratio_{meth3}']
            rows.append(row)
    print(system,n,'done',flush=True)
    return rows

if __name__=='__main__':
    from multiprocessing import Pool
    tasks=[(system,classe,n) for system,classe in {**TRANS,**WIT}.items() for n in NS]
    t0=time.time()
    with Pool(2) as pool:
        parts=pool.map(eval_task,tasks)
    rec=[r for part in parts for r in part]
    print('eval elapsed',round(time.time()-t0,1),'records',len(rec),flush=True)
    globals()['rec']=rec

def pooled(ns,s,meth):
    tr=[r for r in rec if r['transition'] and r['n'] in ns and r['set']==s]
    wi=[r for r in rec if not r['transition'] and r['n'] in ns and r['set']==s]
    if meth=='N0':
        return dict(auc=float(auc([r['score'] for r in tr],[r['score'] for r in wi])),
                    power=float(np.mean([r['alert_N0'] for r in tr])),
                    false=float(np.mean([r['alert_N0'] for r in wi])),
                    loc_median=float(np.median([abs(r['loc']-.5) for r in tr])))
    return dict(auc=float(auc([r[f'ratio_{meth}'] for r in tr],[r[f'ratio_{meth}'] for r in wi])),
                power=float(np.mean([r[f'p_{meth}']<=.05 for r in tr])),
                false=float(np.mean([r[f'p_{meth}']<=.05 for r in wi])),
                loc_median=float(np.median([abs(r['loc']-.5) for r in tr])))

summary={}
for reg,ns in [('court',[40,80,160,320]),('long',[1280,5120])]:
    summary[reg]={meth:{s:pooled(ns,s,meth) for s in 'AFC'} for meth in ['N0','N1','N2','N3']}
per_system={}
for system in list(TRANS)+list(WIT):
    per_system[system]={}
    for reg,ns in [('court',[40,80,160,320]),('long',[1280,5120])]:
        per_system[system][reg]={s:{meth:float(np.mean([(r['alert_N0'] if meth=='N0' else r[f'p_{meth}']<=.05)
            for r in rec if r['system']==system and r['n'] in ns and r['set']==s])) for meth in ['N0','N1','N2','N3']} for s in 'AFC'}
per_n={str(n):{meth:{s:pooled([n],s,meth) for s in 'AFC'} for meth in ['N0','N3']} for n in NS}
warn_rate={s:float(np.mean([r['warn'] for r in rec if r['set']==s])) for s in 'FC'}
# D warn computed per series but stored only via F/C rows; recompute rate from stored? D not in rec sets.
gates={}
gates['fausses_N3']={reg:{s:summary[reg]['N3'][s]['false'] for s in 'FC'} for reg in summary}
gates['fausses_ok']=bool(all(summary[reg]['N3'][s]['false']<=.075 for reg in summary for s in 'FC')
    and all(per_system[w]['long'][s]['N3']<=.15 for w in WIT for s in 'FC'))
gates['gain_court']={s:summary['court']['N3'][s]['auc']-summary['court']['N3']['A']['auc'] for s in 'FC'}
gates['gain_long']={s:summary['long']['N3'][s]['auc']-summary['long']['N3']['A']['auc'] for s in 'FC'}
gates['gain_ok']=bool(max(gates['gain_court'].values())>=.03 and max(gates['gain_long'].values())>=0)
gates['loc_ratio_court']={s:summary['court']['N3'][s]['loc_median']/summary['court']['N3']['A']['loc_median'] for s in 'FC'}
gates['loc_ratio_long']={s:summary['long']['N3'][s]['loc_median']/summary['long']['N3']['A']['loc_median'] for s in 'FC'}
gates['loc_ok']=bool(min(gates['loc_ratio_court'].values())<=.90 and min(gates['loc_ratio_long'].values())<=1.10)
gates['power_N3_vs_N0']={reg:{s:summary[reg]['N3'][s]['power']-summary[reg]['N0'][s]['power'] for s in 'FC'} for reg in summary}
gates['power_ok']=bool(all(v>=-.10 for reg in gates['power_N3_vs_N0'] for v in gates['power_N3_vs_N0'][reg].values()))
gates['abstention_undeclared']=float(np.mean([r['abstain_undeclared'] for r in rec]))
gates['warn_rate_FC']=warn_rate
gates['warn_rate_D']=float(np.mean([r['warn_D'] for r in rec if r['set']=='F']))
gates['warn_ok']=bool(gates['warn_rate_D']>=.95 and all(v<=.20 for v in warn_rate.values()))
gates['integration']=bool(gates['fausses_ok'] and gates['gain_ok'] and gates['loc_ok']
    and gates['power_ok'] and gates['abstention_undeclared']==1.0 and gates['warn_ok'])
out=dict(protocol_sha256=hashlib.sha256((OUT/'PROTOCOLE_GELE.md').read_bytes()).hexdigest(),
         B=B,thresholds_N0={f'{n}|{s}':thr[(n,s)] for n in NS for s in 'AFC'},
         summary=summary,per_system=per_system,per_n=per_n,gates=gates,n_records=len(rec))
(OUT/'resultats.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
(OUT/'records.json').write_text(json.dumps(rec,ensure_ascii=False))
print(json.dumps(dict(summary=summary,gates=gates),indent=2,ensure_ascii=False))
