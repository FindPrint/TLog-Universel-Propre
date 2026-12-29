import json,math,hashlib
from pathlib import Path
import numpy as np
OUT=Path(__file__).parent
src=(OUT.parent/'flux_derives_court'/'run_flux_derives.py').read_text().split('records=[]')[0]
exec(src,globals())

def gen_res(system,n,rng):
    p=8;t=np.arange(n);post=t>=n//2
    if system=='coupling_sign':
        z=ar(rng,n,p,.3);x=z.copy()
        for j in range(0,p,2):
            s=np.where(post,-.75,.75);x[:,j+1]=s*z[:,j]+math.sqrt(1-.75**2)*z[:,j+1]
        return x
    if system=='damping':
        # oscillation amplitude decay rate changes, driven noise
        x=np.zeros((n,p));e=rng.standard_normal((n,p))
        rho=np.where(post,.35,.92);w=.55
        for i in range(2,n): x[i]=2*rho[i]*math.cos(w)*x[i-1]-rho[i]**2*x[i-2]+.55*e[i]
        return x
    if system=='bursts':
        x=ar(rng,n,p,.25);rate=np.where(post,.10,.015)
        mask=rng.random((n,p))<rate[:,None];x[mask]+=rng.standard_normal(mask.sum())*2.2
        return x
    if system=='tails':
        x=ar(rng,n,p,.3);e=rng.standard_t(3,(n,p))/math.sqrt(3)
        x[post]=.55*x[post]+.85*e[post];return x
    if system=='chirp':
        f=.04+.16*t/n;phase=np.cumsum(f)[:,None]+np.linspace(0,2.5,p)[None,:]
        return .8*np.sin(phase)+.65*ar(rng,n,p,.25)
    if system=='garch':
        x=np.zeros((n,p));s2=np.ones(p)
        for i in range(n):
            e=rng.standard_normal(p);x[i]=np.sqrt(s2)*e;s2=.08+.12*x[i]**2+.80*s2
        return x
    if system=='longmem':
        # fractional filter approx d=.35 via FFT spectral synthesis
        f=np.fft.rfftfreq(n);f[0]=f[1]
        spec=(f**-.35)[:,None]*(rng.standard_normal((len(f),p))+1j*rng.standard_normal((len(f),p)))
        x=np.fft.irfft(spec,n=n,axis=0);return zscore(x)
    if system=='logistic_map':
        x=np.zeros((n,p));x[0]=rng.uniform(.15,.85,p)
        for i in range(1,n):x[i]=3.82*x[i-1]*(1-x[i-1])
        return 2*(x-.5)+.25*rng.standard_normal((n,p))
    return generate(system,n,rng)

def residualize(x):
    n=len(x);u=np.linspace(0,1,n)
    B=np.column_stack([np.ones(n),u,u*u,np.sin(2*np.pi*u),np.cos(2*np.pi*u),np.sin(4*np.pi*u),np.cos(4*np.pi*u)])
    Q,_=np.linalg.qr(B);return x-Q@(Q.T@x)

def sets_from(base,rng):
    allx,fam,examples,exfam,dup=derived(base)
    g=np.hstack([dup[:,i:i+1]+.08*rng.standard_normal((len(base),1)) for i in range(dup.shape[1])])
    vol=allx[:,fam==2]
    return {'A':(base,np.array([0,1])),'F':(examples,exfam),'C':(allx,fam),
            'D':(dup,np.zeros(8,int)),'G':(g,np.array([0,0,1,1,2,2,3,3])),'H':(vol,np.zeros(vol.shape[1],int))}

def evaluate(system,n,rep,seed0,transition):
    rng=np.random.default_rng(seed0+abs(hash((system,n,rep)))%100000000)
    oracle=gen_res(system,n,rng);base=oracle[:,:2]
    out=[]
    for sname,(mat,fam) in sets_from(base,rng).items():
        mr,deff,_=corr_metrics(mat);nf=len(set(fam.tolist()))
        admitted=bool(deff>=3 and mr<=.75 and nf>=3)
        splits,prof=t_profile(residualize(mat))
        score,loc,width=scan_from_profile(splits,prof,n,fam if sname!='A' else None)
        out.append(dict(system=system,transition=transition,n=n,rep=rep,set=sname,score=score,loc=loc,width90=width,
                        mean_abs_r=mr,d_eff=deff,n_families=nf,admitted=admitted))
    return out

# calibration thresholds, fresh seeds, known witnesses only for q95 by n
cal=[]
for system in ['ar','trend','sigmoid','periodic']:
    for n in NS:
        for rep in range(160):cal+=evaluate(system,n,rep,2026124101,False)
thr={(n,s):float(np.percentile([r['score'] for r in cal if r['n']==n and r['set']==s],95)) for n in NS for s in 'AFC'}
TRANS=['coupling_sign','damping','bursts','tails'];WIT=['chirp','garch','longmem','logistic_map']
rec=[]
for system in TRANS+WIT:
    for n in NS:
        for rep in range(120):rec+=evaluate(system,n,rep,2026124201,system in TRANS)

def pooled(ns,s):
    tr=[r for r in rec if r['transition'] and r['n'] in ns and r['set']==s]
    wi=[r for r in rec if not r['transition'] and r['n'] in ns and r['set']==s]
    tra=[r for r in tr if r['admitted']];wia=[r for r in wi if r['admitted']]
    d=dict(admission_trans=float(np.mean([r['admitted'] for r in tr])),admission_wit=float(np.mean([r['admitted'] for r in wi])),
           d_eff_median=float(np.median([r['d_eff'] for r in tr+wi])),mean_abs_r_median=float(np.median([r['mean_abs_r'] for r in tr+wi])),
           width90_median=float(np.median([r['width90'] for r in tra])) if tra else None)
    if s in 'AFC':
        # A has no guard (2 flux) -> admitted flag false by construction; use all for A baseline
        trx=tr if s=='A' else tra;wix=wi if s=='A' else wia
        d.update(auc=float(auc([r['score'] for r in trx],[r['score'] for r in wix])) if trx and wix else None,
                 power=float(np.mean([r['score']>thr[(r['n'],s)] for r in trx])) if trx else None,
                 false=float(np.mean([r['score']>thr[(r['n'],s)] for r in wix])) if wix else None,
                 loc_median=float(np.median([abs(r['loc']-.5) for r in trx])) if trx else None,
                 n_admitted_trans=len(tra),n_admitted_wit=len(wia))
    return d
summary={reg:{s:pooled(ns,s) for s in 'AFCDGH'} for reg,ns in [('court',[40,80,160,320]),('long',[1280,5120])]}
per_n={str(n):{s:pooled([n],s) for s in 'AFCDGH'} for n in NS}
per_system={}
for system in TRANS+WIT:
    per_system[system]={reg:{s:None for s in 'AFC'} for reg in ['court','long']}
    for reg,ns in [('court',[40,80,160,320]),('long',[1280,5120])]:
        for s in 'AFC':
            rr=[r for r in rec if r['system']==system and r['n'] in ns and r['set']==s]
            adm=[r for r in rr if r['admitted']] if s!='A' else rr
            per_system[system][reg][s]=dict(admission=float(np.mean([r['admitted'] for r in rr])),
                alert=float(np.mean([r['score']>thr[(r['n'],s)] for r in adm])) if adm else None,
                loc_median=float(np.median([abs(r['loc']-.5) for r in adm])) if adm else None)
gates={}
gates['admission_FC']=all(summary[r][s]['admission_trans']>=.8 and summary[r][s]['admission_wit']>=.8 for r in summary for s in 'FC')
rej=[]
for s in 'DGH':
    rr=[r for r in rec if r['set']==s];rej.append(1-np.mean([r['admitted'] for r in rr]))
gates['rejet_DGH_pool']=float(np.mean(rej));gates['rejet_ok']=bool(np.mean(rej)>=.95)
gates['fausses_ok']=all(summary[r][s]['false']<=.075 for r in summary for s in 'FC')
best_short=max('FC',key=lambda s:summary['court'][s]['auc']);best_long=max('FC',key=lambda s:summary['long'][s]['auc'])
gates['gain_court']={s:summary['court'][s]['auc']-summary['court']['A']['auc'] for s in 'FC'}
gates['gain_long']={s:summary['long'][s]['auc']-summary['long']['A']['auc'] for s in 'FC'}
gates['gain_ok']=bool(max(gates['gain_court'].values())>=.03 and max(gates['gain_long'].values())>=0 and
    all(summary[r][s]['power']>=summary[r]['A']['power']-.05 for r in summary for s in 'FC'))
gates['loc_court_ratio']={s:summary['court'][s]['loc_median']/summary['court']['A']['loc_median'] for s in 'FC'}
gates['loc_long_ratio']={s:summary['long'][s]['loc_median']/summary['long']['A']['loc_median'] for s in 'FC'}
gates['loc_ok']=bool(min(gates['loc_court_ratio'].values())<=.90 and min(gates['loc_long_ratio'].values())<=1.10)
gates['integration']=bool(gates['admission_FC'] and gates['rejet_ok'] and gates['fausses_ok'] and gates['gain_ok'] and gates['loc_ok'])
out=dict(protocol_sha256=hashlib.sha256((OUT/'PROTOCOLE_GELE.md').read_bytes()).hexdigest(),
         thresholds={f'{n}|{s}':thr[(n,s)] for n in NS for s in 'AFC'},summary=summary,per_n=per_n,per_system=per_system,gates=gates)
(OUT/'resultats.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
print(json.dumps(dict(summary=summary,gates=gates),indent=2,ensure_ascii=False))
