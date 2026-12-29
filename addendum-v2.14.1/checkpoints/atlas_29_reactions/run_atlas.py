import numpy as np, json, csv, itertools, math, importlib.util, os
from concurrent.futures import ProcessPoolExecutor
ROOT='/home/hatch/workspace/tlog-prive-niveau-superieur'
OUT=os.path.join(ROOT,'checkpoints/atlas_29_reactions')
spec=importlib.util.spec_from_file_location('mono',ROOT+'/monolith/TLog_Universel_Propre.py')
mono=importlib.util.module_from_spec(spec); spec.loader.exec_module(mono)
FAM={'C2_rugosite':mono.CHAMPS_BATTERIE_PAR_GROUPE['rugosite'],'C3_transition':mono.CHAMPS_BATTERIE_PAR_GROUPE['transition'],'C5_complexite':mono.CHAMPS_BATTERIE_PAR_GROUPE['complexite'],'C6_chaos':mono.CHAMPS_BATTERIE_PAR_GROUPE['chaos']}
FIELDS=[f for v in FAM.values() for f in v]
NUM=[f for f in FIELDS if f!='SpectralRegime']

def gen(system,p,seed,n=1024):
    rng=np.random.default_rng(seed)
    if system=='AR1':
        x=np.zeros(n+500); e=rng.normal(size=n+500)
        for i in range(1,len(x)): x[i]=p*x[i-1]+e[i]
        return x[500:]
    if system=='logistique':
        x=np.empty(n+500); x[0]=0.1+0.8*rng.random()
        for i in range(1,len(x)): x[i]=p*x[i-1]*(1-x[i-1])
        return x[500:]+rng.normal(0,1e-6,n)
    if system=='sinus_bruit':
        t=np.arange(n); return np.sin(2*np.pi*t/64)+p*rng.normal(size=n)
    if system=='Lorenz':
        dt=.01; x,y,z=rng.normal(size=3); out=[]
        for i in range((n+500)*5):
            dx=10*(y-x); dy=x*(p-z)-y; dz=x*y-8/3*z
            x+=dt*dx; y+=dt*dy; z+=dt*dz
            if i%5==0: out.append(x)
        return np.array(out[500:500+n])
    if system=='Henon':
        x,y=0.1*rng.normal(size=2); out=[]
        for i in range(n+500):
            x,y=1-p*x*x+y,0.3*x
            if i>=500: out.append(x)
        return np.array(out)+rng.normal(0,1e-6,n)
    if system=='MackeyGlass':
        tau=int(round(p)); hist=list(1.2+0.1*rng.normal(size=tau+1)); out=[]
        for i in range(n+1000):
            xd=hist[0]; x=hist[-1]; dx=0.2*xd/(1+xd**10)-0.1*x; hist=hist[1:]+[x+dx]
            if i>=1000: out.append(x)
        return np.array(out)
    if system=='fBm':
        # spectral synthesis increments then cumsum, H=p
        f=np.fft.rfftfreq(n); f[0]=f[1]
        amp=f**(-(p-0.5)); ph=rng.uniform(0,2*np.pi,len(f))
        inc=np.fft.irfft(amp*np.exp(1j*ph),n); inc=(inc-inc.mean())/(inc.std()+1e-12)
        return np.cumsum(inc)
    if system=='double_puits':
        x=0.1*rng.normal(); out=[]; dt=.05
        for i in range(n+500):
            x+=dt*(x-x**3)+math.sqrt(2*p*dt)*rng.normal()
            if i>=500: out.append(x)
        return np.array(out)
    raise ValueError(system)
SYSTEMS={
 'calibration':[('AR1',0,.95),('logistique',3.4,4.0),('sinus_bruit',.05,2),('Lorenz',20,35)],
 'reserve':[('Henon',.8,1.4),('MackeyGlass',10,30),('fBm',.1,.9),('double_puits',.05,1.0)]}
def job(args):
    split,si,system,lo,hi,level,rep=args
    p=float(np.linspace(lo,hi,9)[level]); base=2026122901 if split=='calibration' else 2026123901
    seed=base+si*10000+level*100+rep
    x=gen(system,p,seed); b=mono.batterie_champs(x)
    return {'split':split,'systeme':system,'niveau':level,'parametre':p,'replicat':rep,'graine':seed,**b}
def spearman(a,b):
    def rank(v):
        v=np.array(v,float); order=np.argsort(v); r=np.empty(len(v)); r[order]=np.arange(len(v))
        # average ties simple
        for val in np.unique(v):
            idx=np.where(v==val)[0]; r[idx]=r[idx].mean()
        return r
    if len(a)<3:return None
    return float(np.corrcoef(rank(a),rank(b))[0,1])
def main():
    jobs=[]
    for split,systems in SYSTEMS.items():
        for si,(system,lo,hi) in enumerate(systems):
            for level in range(9):
                for rep in range(4):jobs.append((split,si,system,lo,hi,level,rep))
    if os.path.exists(OUT+'/records.csv'):
        with open(OUT+'/records.csv') as f:
            rows=[]
            for r in csv.DictReader(f):
                for k in ('niveau','replicat','graine'):r[k]=int(r[k])
                r['parametre']=float(r['parametre'])
                for k in NUM:
                    try:r[k]=float(r[k]) if r[k] not in ('',None) else None
                    except:r[k]=None
                rows.append(r)
    else:
        with ProcessPoolExecutor(max_workers=2) as ex: rows=list(ex.map(job,jobs))
        with open(OUT+'/records.csv','w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    # effects
    effects=[]
    for split,systems in SYSTEMS.items():
      for system,lo,hi in systems:
        sub=[r for r in rows if r['split']==split and r['systeme']==system]
        for fam,fields in FAM.items():
         for field in fields:
          if field=='SpectralRegime':
            cats={}
            for lev in range(9):cats[str(lev)]=sorted(set(str(r[field]) for r in sub if r['niveau']==lev))
            effects.append({'split':split,'systeme':system,'famille':fam,'estimateur':field,'categoriel':cats});continue
          med=[]; mads=[]
          for lev in range(9):
            vals=np.array([r[field] for r in sub if r['niveau']==lev and isinstance(r[field],(int,float)) and np.isfinite(r[field])],float)
            med.append(float(np.median(vals)) if len(vals) else np.nan)
            mads.append(float(np.median(np.abs(vals-np.median(vals)))) if len(vals) else np.nan)
          noise=1.4826*np.nanmedian(mads)+1e-12
          low=np.nanmedian(med[:3]);high=np.nanmedian(med[6:]); eff=(high-low)/noise
          onset=None
          if abs(eff)>=1 and high!=low:
            target=low+0.5*(high-low)
            for lev,v in enumerate(med):
                if (high>low and v>=target) or (high<low and v<=target):onset=lev;break
          effects.append({'split':split,'systeme':system,'famille':fam,'estimateur':field,'effet_signe':float(eff),'sensibilite':float(abs(eff)),'reactif':bool(abs(eff)>=1),'signe':int(np.sign(eff)) if np.isfinite(eff) else 0,'onset':onset,'trajectoire_mediane':med,'bruit_mad':float(noise)})
    with open(OUT+'/effets.json','w') as f:json.dump(effects,f,indent=2,ensure_ascii=False)
    with open(OUT+'/effets.csv','w',newline='') as f:
        keys=['split','systeme','famille','estimateur','effet_signe','sensibilite','reactif','signe','onset']
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
        for e in effects:
            if 'effet_signe' in e:w.writerow({k:e[k] for k in keys})
    # consensus
    consensus={}
    for field in NUM:
        cal=[e for e in effects if e['split']=='calibration' and e['estimateur']==field]
        signs=[e['signe'] for e in cal]; react=sum(e['reactif'] for e in cal)
        sign=0
        for s in (-1,1):
            if signs.count(s)>=3 and react>=2:sign=s
        consensus[field]={'signe':sign,'reactifs_calibration':react,'signes_calibration':signs,
          'onset_median_calibration':float(np.median([e['onset'] for e in cal if e['onset'] is not None])) if any(e['onset'] is not None for e in cal) else None}
    # sign transfer per family
    fam_res={}
    total_ok=total=0
    for fam,fields in FAM.items():
        ok=n=0
        for field in fields:
            if field not in consensus or consensus[field]['signe']==0:continue
            for e in effects:
                if e['split']=='reserve' and e['estimateur']==field and e.get('reactif'):
                    n+=1;ok+=int(e['signe']==consensus[field]['signe'])
        fam_res[fam]={'accords':ok,'cellules':n,'proportion':ok/n if n else None};total_ok+=ok;total+=n
    # onset transfer
    pairs_on=[]
    for field in NUM:
        cal=[e['onset'] for e in effects if e['split']=='calibration' and e['estimateur']==field and e['onset'] is not None]
        res=[e['onset'] for e in effects if e['split']=='reserve' and e['estimateur']==field and e['onset'] is not None]
        if cal and res:pairs_on.append((field,float(np.median(cal)),float(np.median(res))))
    rho=spearman([x[1] for x in pairs_on],[x[2] for x in pairs_on]) if len(pairs_on)>=8 else None
    # opposite pairs
    opp=[];same=[]
    for a,b in itertools.combinations(NUM,2):
        sa,sb=consensus[a]['signe'],consensus[b]['signe']
        if sa==0 or sb==0:continue
        systems=[]
        for system,lo,hi in SYSTEMS['reserve']:
            ea=next(e for e in effects if e['split']=='reserve' and e['systeme']==system and e['estimateur']==a)
            eb=next(e for e in effects if e['split']=='reserve' and e['systeme']==system and e['estimateur']==b)
            systems.append({'systeme':system,'a_signe':ea['signe'],'b_signe':eb['signe'],'a_reactif':ea['reactif'],'b_reactif':eb['reactif'],'onsets':[ea['onset'],eb['onset']]})
        if sa==-sb:
            good=sum(1 for s in systems if s['a_reactif'] and s['b_reactif'] and s['a_signe']==-s['b_signe'])
            opp.append({'a':a,'b':b,'systemes_transferes':good,'transfere':good>=2,'detail':systems})
        elif sa==sb:
            good=sum(1 for s in systems if s['a_reactif'] and s['b_reactif'] and s['a_signe']==s['b_signe'])
            same.append({'a':a,'b':b,'systemes_transferes':good,'transfere':good>=2,'detail':systems})
    gates={
      'signes':{'accords':total_ok,'cellules':total,'proportion':total_ok/total if total else None,'par_famille':fam_res,
        'tenu':bool(total and total_ok/total>=.70 and all(v['proportion'] is None or v['cellules']<5 or v['proportion']>=.50 for v in fam_res.values()))},
      'ordre_onset':{'n_estimateurs':len(pairs_on),'spearman':rho,'paires':pairs_on,'tenu':bool(rho is not None and rho>=.50)},
      'paires_opposees':{'candidates':len(opp),'transferees':sum(x['transfere'] for x in opp),'proportion':sum(x['transfere'] for x in opp)/len(opp) if opp else None,
        'tenu':bool(len(opp)>=10 and sum(x['transfere'] for x in opp)/len(opp)>=.50)}}
    gates['integration_justifiee']=all(gates[k]['tenu'] for k in gates)
    result={'protocole_sha256':'ddf260e28bfda3bad07217b965d1da1f7f4baf921325b2cf9fc5f843835453ee','champs':FIELDS,'familles':{k:list(v) for k,v in FAM.items()},'consensus':consensus,'portes':gates,
      'paires_opposees':opp,'paires_meme_sens':same,'aucune_moyenne_valeurs':True,'verdict_regime':None,'prediction':'NON_DEMONTREE'}
    with open(OUT+'/resultats.json','w') as f:json.dump(result,f,indent=2,ensure_ascii=False)
    print(json.dumps(gates,indent=2,ensure_ascii=False))
    print('consensus',consensus)
if __name__=='__main__':main()
