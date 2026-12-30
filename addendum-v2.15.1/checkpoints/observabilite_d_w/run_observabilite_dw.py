import numpy as np, json, os, importlib.util
from concurrent.futures import ProcessPoolExecutor, as_completed
ROOT='/home/hatch/workspace/tlog-prive-niveau-superieur'
OUT=os.path.join(ROOT,'checkpoints/observabilite_d_w')
spec=importlib.util.spec_from_file_location('mono',ROOT+'/monolith/TLog_Universel_Propre.py')
mono=importlib.util.module_from_spec(spec); spec.loader.exec_module(mono)
REF={'sinus_faible':1.0,'henon':1.21,'lorenz':2.05,'fbm03':1.7,'fbm07':1.3}
SANS=['blanc','ar1_09','marche','sinus_bruit']
FAMS=list(REF)+SANS
CAL=list(range(2026131101,2026131121)); RES=list(range(2026131201,2026131211))
def fbm(rng,H,n=8192):
    # synthèse spectrale: spectre ~ f^-(2H+1), phases aléatoires
    f=np.fft.rfftfreq(n); f[0]=f[1]
    amp=f**(-(H+0.5))
    ph=rng.uniform(0,2*np.pi,len(f))
    spec_c=amp*np.exp(1j*ph); spec_c[0]=0
    x=np.fft.irfft(spec_c,n=n)
    return x/(x.std()+1e-12)
def serie(fam,seed,n=8192):
    rng=np.random.default_rng(seed)
    if fam=='blanc': return rng.normal(size=n)
    if fam=='ar1_09':
        x=np.zeros(n); e=rng.normal(size=n)
        for i in range(1,n): x[i]=0.9*x[i-1]+e[i]
        return x
    if fam=='marche': return np.cumsum(rng.normal(size=n))
    t=np.arange(n)
    if fam=='sinus_faible': return np.sin(2*np.pi*t/64.0)+0.1*rng.normal(size=n)
    if fam=='sinus_bruit': return np.sin(2*np.pi*t/64.0)+rng.normal(size=n)
    if fam=='henon':
        x,y=0.1*rng.normal(),0.1*rng.normal(); out=[]
        for i in range(n+1000):
            x,y=1-1.4*x*x+y,0.3*x
            if i>=1000: out.append(x)
        return np.array(out)
    if fam=='lorenz':
        s=np.array([1.0,1.0,1.0])+0.1*rng.normal(size=3); dt=0.01; out=[]
        def f(s):
            return np.array([10*(s[1]-s[0]),s[0]*(28-s[2])-s[1],s[0]*s[1]-(8/3)*s[2]])
        total=(n*5)+2000
        for i in range(total):
            k1=f(s); k2=f(s+dt/2*k1); k3=f(s+dt/2*k2); k4=f(s+dt*k3)
            s=s+dt/6*(k1+2*k2+2*k3+k4)
            if i>=2000 and (i-2000)%5==0: out.append(s[0])
            if len(out)>=n: break
        return np.array(out[:n])
    if fam=='fbm03': return fbm(rng,0.3,n)
    if fam=='fbm07': return fbm(rng,0.7,n)
    raise ValueError(fam)
def d_echelles(x):
    out={}
    for w in (256,512,1024,2048):
        vals=[]
        for start in range(0,len(x)-w+1,w):
            try: v=mono.correlation_d2(np.asarray(x[start:start+w],float),method='A2')
            except Exception: v=None
            if isinstance(v,(int,float)) and np.isfinite(v): vals.append(float(v))
        out[w]=float(np.median(vals)) if vals else None
    return out
def job(args):
    fam,s=args; x=serie(fam,s)
    return fam,s,d_echelles(x),None,None
if __name__=='__main__':
    cache_path=os.path.join(OUT,'cache_d.json')
    cache={}
    if os.path.exists(cache_path):
        brut=json.load(open(cache_path))
        cache={(k.split('|')[0],int(k.split('|')[1])):v for k,v in brut.items()}
    jobs=[(fam,s) for fam in FAMS for s in RES]
    manquants=[j for j in jobs if j not in cache]
    print('cache',len(cache),'manquants',len(manquants),flush=True)
    if manquants:
        with ProcessPoolExecutor(max_workers=2) as ex:
            for fut in as_completed([ex.submit(job,j) for j in manquants]):
                fam,s,d,d1,d2=fut.result()
                cache[(fam,s)]={'d':{str(k):v for k,v in d.items()},
                                 'd_moitie1':None,'d_moitie2':None}
                brut={f'{f}|{sd}':v for (f,sd),v in cache.items()}
                json.dump(brut,open(cache_path,'w'))
                print('cache',len(cache),'/',len(jobs),flush=True)
    detail={}
    for fam in FAMS:
        detail[fam]={}
        for w in (256,512,1024,2048):
            vals=[cache[(fam,s)]['d'][str(w)] for s in RES]
            fin=[v for v in vals if v is not None]
            med=float(np.median(fin)) if fin else None
            disp=float((np.percentile(fin,75)-np.percentile(fin,25))/(abs(med)+1e-12)) if fin else None
            stab=[]
            frac=len(fin)/len(RES)
            observable=bool(frac>=0.90 and disp is not None and disp<=0.15 and med is not None and med<=3.5)
            detail[fam][str(w)]={'fraction_evaluable':frac,'mediane':med,'dispersion':disp,
                'biais':(med-REF[fam]) if fam in REF and med is not None else None,
                'stabilite_moitie_mediane':float(np.median(stab)) if stab else None,
                'observable':observable}
    par_w={}
    for w in (256,512,1024,2048):
        ref_ok=[f for f in REF if detail[f][str(w)]['observable']
                and detail[f][str(w)]['biais'] is not None and abs(detail[f][str(w)]['biais'])<=0.25]
        sans_non=[f for f in SANS if not detail[f][str(w)]['observable']]
        par_w[str(w)]={'ref_observables_biais_ok':ref_ok,'n_ref_ok':len(ref_ok),
                       'sans_non_observables':sans_non,'n_sans_non':len(sans_non),
                       'porte_A':len(ref_ok)>=4,'porte_B':len(sans_non)>=3}
    echelles_AB=[w for w in par_w if par_w[w]['porte_A'] and par_w[w]['porte_B']]
    best=max(par_w[w]['n_ref_ok'] for w in par_w)
    statique=par_w['2048']['n_ref_ok']
    if best>statique: porte_C='echelle_apporte'
    elif statique==5: porte_C='statique_suffit_5sur5'
    else: porte_C='echelle_n_apporte_pas'
    out={'protocole_sha256':open(OUT+'/PROTOCOLE_GELE.sha256').read().split()[0],
         'detail':detail,'par_echelle':par_w,'echelles_A_et_B':echelles_AB,
         'observabilite_tenue':bool(echelles_AB),'porte_C':porte_C,
         'integration_justifiee':False,'verdict_regime':None,'prediction':'NON_DEMONTREE'}
    json.dump(out,open(OUT+'/resultats.json','w'),indent=1,ensure_ascii=False)
    print(json.dumps({'par_echelle':par_w,'echelles_A_et_B':echelles_AB,
                      'observabilite_tenue':out['observabilite_tenue'],'porte_C':porte_C},
                     indent=1,ensure_ascii=False))
    for fam in FAMS:
        print(fam,{w:(round(detail[fam][w]['mediane'],3) if detail[fam][w]['mediane'] is not None else None,
                      round(detail[fam][w]['dispersion'],3) if detail[fam][w]['dispersion'] is not None else None,
                      detail[fam][w]['observable']) for w in detail[fam]})
