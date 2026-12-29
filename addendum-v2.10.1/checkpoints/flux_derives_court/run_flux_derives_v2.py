import json, math, hashlib
from pathlib import Path
import numpy as np
from scipy.signal import lfilter
OUT=Path(__file__).parent
src=(OUT/'run_flux_derives.py').read_text().split('records=[]')[0]
exec(src,globals())
# override reps/systems
REPS=120

def generate2(system,n,rng):
    p=8; t=np.arange(n); post=t>=n//2
    if system=='ar_shift':
        e=rng.standard_normal((n,p)); x=np.zeros((n,p))
        rho=np.where(post,.75,.10)
        for i in range(1,n): x[i]=rho[i]*x[i-1]+math.sqrt(1-rho[i]**2)*e[i]
        return x
    if system=='smooth_mv':
        phase=np.linspace(0,2.5,p)[None,:]
        mean=.55*np.sin(2*np.pi*t/n)[:,None]+.1*np.sin(phase)
        sd=.9+.35*np.sin(2*np.pi*t/n+1.0)[:,None]
        return mean+ar(rng,n,p,.35)*sd
    if system=='tanh_ar':
        z=ar(rng,n,p,.65); return 1.2*np.tanh(z)
    return generate(system,n,rng)

def residualize(x):
    n=len(x); u=np.linspace(0,1,n)
    B=np.column_stack([np.ones(n),u,u*u,np.sin(2*np.pi*u),np.cos(2*np.pi*u),np.sin(4*np.pi*u),np.cos(4*np.pi*u)])
    Q,_=np.linalg.qr(B)
    return x-Q@(Q.T@x)

records=[]; cond={}; corr_rec=[]; ablation=[]; rotation=[]; nested={}
nested_ks=[0,2,4,6,10,14,18]
for phase,trans,wit,seed0 in [
 ('selection',['mean','variance','correlation','frequency'],['ar','trend','sigmoid','periodic'],2026123001),
 ('confirmatoire',['ar_shift'],['smooth_mv','tanh_ar'],2026123101)]:
  for system in trans+wit:
    is_trans=system in trans
    for n in NS:
      condX={'A':[],'C':[],'F':[],'E':[]}; condy=[]; condg=[]
      for rep in range(REPS):
        rng=np.random.default_rng(seed0+hash((phase,system,n,rep,'v2'))%100000000)
        oracle=generate2(system,n,rng); base=oracle[:,:2]
        allx,fam,examples,exfam,dup=derived(base)
        mats={'A':base,'B':allx,'C':allx,'D':dup,'E':oracle,'F':examples}
        groups={'C':fam,'F':exfam}; profs={}
        for sname,mat in mats.items():
            splits,prof=t_profile(residualize(mat)); profs[sname]=(splits,prof)
            score,loc,width=scan_from_profile(splits,prof,n,groups.get(sname))
            splitsr,profr=t_profile(mat); scorer,locr,widthr=scan_from_profile(splitsr,profr,n,groups.get(sname))
            records.append(dict(phase=phase,system=system,transition=is_trans,n=n,rep=rep,set=sname,score=score,loc=loc,width90=width,lien_score=scorer))
        if rep<40:
            for sname,mat in [('A',base),('B',allx),('F',examples),('D',dup),('E',oracle)]:
                mr,deff,condn=corr_metrics(mat)
                corr_rec.append(dict(phase=phase,system=system,transition=is_trans,n=n,rep=rep,set=sname,mean_abs_r=mr,d_eff=deff,tlog_like=(deff-4)*math.log(n)))
        if is_trans:
            for sname,mat in [('A',base),('C',allx),('F',examples),('E',oracle)]: condX[sname].extend(summaries(mat))
            condy.extend([0,1]); condg.extend([rep,rep])
        if phase=='selection':
            splits,prof=profs['B']
            for k in nested_ks:
                score,loc,width=scan_from_profile(splits,prof[:,:2+k],n)
                nested.setdefault((n,k,is_trans),[]).append(score)
        if rep<80 and n in [80,320,1280]:
            splits,prof=profs['C']
            for g,gname in enumerate(['level','difference','volatility','nonlinear','cross']):
                keep=fam!=g; score,loc,width=scan_from_profile(splits,prof[:,keep],n,fam[keep])
                ablation.append(dict(phase=phase,system=system,transition=is_trans,n=n,rep=rep,removed=gname,score=score,loc=loc))
        if rep<60 and n in [80,320,1280]:
            controls={'base_x':allx[:,0],'diff_x':allx[:,2],'vol_x':allx[:,10],'cross_xy':allx[:,-4]}
            for cname,cv in controls.items():
                order=np.argsort(cv); splits,prof=t_profile(residualize(allx[order]))
                score,loc,width=scan_from_profile(splits,prof,n,fam)
                rotation.append(dict(phase=phase,system=system,transition=is_trans,n=n,rep=rep,control=cname,score=score,loc=loc))
      if is_trans:
        key=(phase,n)
        if key not in cond: cond[key]={'X':{k:[] for k in condX},'y':[],'g':[]}
        offset=len(cond[key]['y'])//2
        for k in condX: cond[key]['X'][k].extend(condX[k])
        cond[key]['y'].extend(condy); cond[key]['g'].extend([g+offset for g in condg])

thresholds={(n,s):float(np.percentile([r['score'] for r in records if r['phase']=='selection' and not r['transition'] and r['n']==n and r['set']==s],95)) for n in NS for s in 'ABCDEF'}
summary={}
for phase in ['selection','confirmatoire']:
 summary[phase]={}
 for n in NS:
  summary[phase][str(n)]={}
  for sname in 'ABCDEF':
    tr=[r for r in records if r['phase']==phase and r['transition'] and r['n']==n and r['set']==sname]
    wi=[r for r in records if r['phase']==phase and not r['transition'] and r['n']==n and r['set']==sname]
    thr=thresholds[(n,sname)]
    summary[phase][str(n)][sname]=dict(auc_rank=auc([r['score'] for r in tr],[r['score'] for r in wi]),
      lien_auc=auc([r['lien_score'] for r in tr],[r['lien_score'] for r in wi]),
      power=float(np.mean([r['score']>thr for r in tr])),false=float(np.mean([r['score']>thr for r in wi])),
      loc_mae_median=float(np.median([abs(r['loc']-.5) for r in tr])),width90_median=float(np.median([r['width90'] for r in tr])),
      score_wit_median=float(np.median([r['score'] for r in wi])),score_trans_median=float(np.median([r['score'] for r in tr])),threshold=thr)
cond_out={}
for (phase,n),d in cond.items():
 cond_out[f'{phase}|{n}']={}
 for sname in ['A','C','F','E']:
    a,ll=logistic_cv(d['X'][sname],d['y'],d['g'],seed=n); cond_out[f'{phase}|{n}'][sname]=dict(auc=a,logloss=ll)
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
    corr_out[phase][str(n)][sname]=dict(mean_abs_r=float(np.median([r['mean_abs_r'] for r in rr])),d_eff=float(np.median([r['d_eff'] for r in rr])),
      tlog_like_wit_median=float(np.median([r['tlog_like'] for r in rr if not r['transition']])))
nested_out={}
for n in NS:
 nested_out[str(n)]={}; ba=auc(nested[(n,0,True)],nested[(n,0,False)]); oa=summary['selection'][str(n)]['E']['auc_rank']
 for k in nested_ks:
    a=auc(nested[(n,k,True)],nested[(n,k,False)])
    nested_out[str(n)][str(k)]=dict(auc=a,gain=a-ba,frac_oracle=(a-ba)/(oa-ba) if oa>ba else None)
 need=[k for k in nested_ks if nested_out[str(n)][str(k)]['frac_oracle'] is not None and nested_out[str(n)][str(k)]['frac_oracle']>=.9]
 nested_out[str(n)]['k_for_90pct_oracle_gain']=min(need) if need else None
abl_out={}; rot_out={}
for phase in ['selection','confirmatoire']:
 abl_out[phase]={}; rot_out[phase]={}
 for n in [80,320,1280]:
  full=[r for r in records if r['phase']==phase and r['n']==n and r['set']=='C' and r['rep']<80]
  abl_out[phase][str(n)]={'full':auc([r['score'] for r in full if r['transition']],[r['score'] for r in full if not r['transition']])}
  for gname in ['level','difference','volatility','nonlinear','cross']:
    rr=[r for r in ablation if r['phase']==phase and r['n']==n and r['removed']==gname]
    abl_out[phase][str(n)][gname]=auc([r['score'] for r in rr if r['transition']],[r['score'] for r in rr if not r['transition']])
  rot_out[phase][str(n)]={}
  for cname in ['base_x','diff_x','vol_x','cross_xy']:
    rr=[r for r in rotation if r['phase']==phase and r['n']==n and r['control']==cname]
    rot_out[phase][str(n)][cname]=dict(auc=auc([r['score'] for r in rr if r['transition']],[r['score'] for r in rr if not r['transition']]),
      loc_sd_trans=float(np.std([r['loc'] for r in rr if r['transition']])),score_wit_median=float(np.median([r['score'] for r in rr if not r['transition']])))
def pooled(phase,ns,s):
 locs=[abs(r['loc']-.5) for n in ns for r in records if r['phase']==phase and r['transition'] and r['n']==n and r['set']==s]
 return dict(auc_mean=float(np.mean([summary[phase][str(n)][s]['auc_rank'] for n in ns])),
  power_mean=float(np.mean([summary[phase][str(n)][s]['power'] for n in ns])),
  false_mean=float(np.mean([summary[phase][str(n)][s]['false'] for n in ns])),
  loc_mae_median=float(np.median(locs)))
gates={s:dict(short=pooled('confirmatoire',[40,80,160,320],s),long=pooled('confirmatoire',[1280,5120],s),
 short_selection=pooled('selection',[40,80,160,320],s),long_selection=pooled('selection',[1280,5120],s)) for s in 'ABCDEF'}
cond_pooled={}
for label,phase,ns in [('selection_short','selection',[40,80,160,320]),('confirmatoire_short','confirmatoire',[40,80,160,320]),('confirmatoire_long','confirmatoire',[1280,5120])]:
 cond_pooled[label]={s:dict(delta_auc=float(np.mean([cond_out[f'{phase}|{n}'][s]['delta_auc_vs_A'] for n in ns])),
  logloss_gain=float(np.mean([cond_out[f'{phase}|{n}'][s]['logloss_gain_vs_A'] for n in ns]))) for s in ['C','F','E']}
out=dict(protocol_v2_sha256=hashlib.sha256((OUT/'PROTOCOLE_GELE_V2.md').read_bytes()).hexdigest(),summary=summary,conditional=cond_out,
 conditional_pooled=cond_pooled,correlation=corr_out,nested=nested_out,ablation=abl_out,rotation=rot_out,gates=gates)
(OUT/'resultats_v2.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
print(json.dumps(dict(gates=gates,cond_pooled=cond_pooled,nested={n:nested_out[n]['k_for_90pct_oracle_gain'] for n in nested_out}),indent=2))
