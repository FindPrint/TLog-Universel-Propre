import numpy as np, json, csv, os, hashlib, importlib.util, io, urllib.request, itertools, re, zipfile
from concurrent.futures import ProcessPoolExecutor
from scipy.io import loadmat
ROOT='/home/hatch/workspace/tlog-prive-niveau-superieur'
OUT=os.path.join(ROOT,'checkpoints/calibration_locale_second_domaine')
spec=importlib.util.spec_from_file_location('mono',ROOT+'/monolith/TLog_Universel_Propre.py')
mono=importlib.util.module_from_spec(spec); spec.loader.exec_module(mono)
FAM={'C2_rugosite':mono.CHAMPS_BATTERIE_PAR_GROUPE['rugosite'],'C3_transition':mono.CHAMPS_BATTERIE_PAR_GROUPE['transition'],'C5_complexite':mono.CHAMPS_BATTERIE_PAR_GROUPE['complexite'],'C6_chaos':mono.CHAMPS_BATTERIE_PAR_GROUPE['chaos']}
FIELDS=[f for v in FAM.values() for f in v]; NUM=[f for f in FIELDS if f!='SpectralRegime']
CONDS=[(pas,n,b) for pas in (1,2) for n in (512,1024) for b in (0.0,0.5,1.5)]
CAL=list(range(1,8)); RES=list(range(8,15))
def cond_mes(x):
    x=np.asarray(x,float); xc=x-x.mean(); p=np.abs(np.fft.rfft(xc))**2; p=p[1:]
    q=p/(p.sum()+1e-300)
    return {'periodicite':float(q.max()),'bruit_mesure':float(q[len(q)//2:].sum()),
      'lag1':float(np.corrcoef(x[:-1],x[1:])[0,1]) if x.std()>0 else 0.0,
      'entropie_spectrale':float(-(q*np.log(q+1e-300)).sum()/np.log(len(q)))}
def med(v):
    v=[x for x in v if isinstance(x,(int,float)) and np.isfinite(x)]
    return float(np.median(v)) if v else None
def job(args):
    subj,ci,pas,n,bruit,level,rep,x=args
    x=np.asarray(x,float)
    if bruit>0:
        seed=2026128001+subj*100000+ci*1000+level*100+rep
        rng=np.random.default_rng(seed); x=x+bruit*(x.std()+1e-12)*rng.normal(size=len(x))
    b=mono.batterie_champs(x)
    row={'sujet':subj,'cellule':ci,'pas':pas,'n':n,'bruit_ajoute':bruit,'niveau':level,'replicat':rep}
    row.update(cond_mes(x))
    row.update({k:(float(v) if isinstance(v,(int,float)) and v==v else (v if isinstance(v,str) else None)) for k,v in b.items()})
    return row
def signes_cells(rows,subjects):
    cells=[]
    for g in subjects:
        for ci,(pas,n,bruit) in enumerate(CONDS):
            sub=[r for r in rows if r['sujet']==g and r['cellule']==ci]
            low=[r for r in sub if r['niveau']==0]; high=[r for r in sub if r['niveau']==1]
            if not low or not high: continue
            cond={k:med([r[k] for r in low]) for k in ('periodicite','bruit_mesure','lag1','entropie_spectrale')}
            cond.update({'pas':pas,'log2n':float(np.log2(n)),'bruit_ajoute':bruit})
            signes={}
            for fld in NUM:
                ml,mh=med([r[fld] for r in low]),med([r[fld] for r in high])
                if ml is None or mh is None: signes[fld]=(0,False,None); continue
                dev=[]
                for grp,m in ((low,ml),(high,mh)):
                    dev+=[abs(r[fld]-m) for r in grp if isinstance(r[fld],(int,float)) and np.isfinite(r[fld])]
                noise=1.4826*(np.median(dev) if dev else 0)+1e-12
                eff=(mh-ml)/noise
                signes[fld]=(int(np.sign(mh-ml)),bool(abs(eff)>=0.75),float(eff))
            cells.append({'groupe':g,'cellule':ci,'cond':cond,'signes':signes})
    return cells
def strate(c):
    return ('bruit0' if c['cond']['bruit_ajoute']==0 else 'bruitpos')+('_perbas' if c['cond']['periodicite']<0.10 else '_perhaut')
def eval_pairs(cells,selected):
    ev=opp=ev_all=opp_all=0; detail=[]; par_sujet={}
    for s in selected:
        rr=[c for c in cells if strate(c)==s['strate'] and c['signes'][s['a']][1] and c['signes'][s['b']][1] and c['signes'][s['a']][0]!=0 and c['signes'][s['b']][0]!=0]
        o=sum(c['signes'][s['a']][0]==-c['signes'][s['b']][0] for c in rr)
        ev+=len(rr); opp+=o
        ra=[c for c in cells if c['signes'][s['a']][1] and c['signes'][s['b']][1] and c['signes'][s['a']][0]!=0 and c['signes'][s['b']][0]!=0]
        oa=sum(c['signes'][s['a']][0]==-c['signes'][s['b']][0] for c in ra)
        ev_all+=len(ra); opp_all+=oa
        detail.append({**s,'n_eval':len(rr),'opposees':o})
        for c in rr:
            d=par_sujet.setdefault(c['groupe'],[0,0]); d[0]+=1; d[1]+=int(c['signes'][s['a']][0]==-c['signes'][s['b']][0])
    out={'selections':len(selected),'cellules_evaluables':ev,'opposees':opp,
     'proportion':opp/ev if ev else None,
     'hors_strate_proportion':opp_all/ev_all if ev_all else None,'hors_strate_evaluables':ev_all,
     'gain_vs_hors_strate':(opp/ev-opp_all/ev_all) if ev and ev_all else None,
     'sujets_evaluables':len([k for k,v in par_sujet.items() if v[0]>0]),
     'par_sujet':{str(k):{'evaluable':v[0],'opposees':v[1],'proportion':v[1]/v[0] if v[0] else None} for k,v in sorted(par_sujet.items())},
     'par_strate':{},'detail':detail}
    for st in sorted(set(s['strate'] for s in selected)):
        dd=[d for d in detail if d['strate']==st]; e=sum(d['n_eval'] for d in dd); o=sum(d['opposees'] for d in dd)
        out['par_strate'][st]={'evaluable':e,'opposees':o,'proportion':o/e if e else None}
    return out

meta_path=OUT+'/uschad_meta.json'
if not os.path.exists(OUT+'/records.csv'):
    zip_url='https://sipi.usc.edu/had/USC-HAD.zip'
    raw_zip=urllib.request.urlopen(urllib.request.Request(zip_url,headers={'User-Agent':'tlog-research'}),timeout=300).read()
    zip_sha=hashlib.sha256(raw_zip).hexdigest()
    zf=zipfile.ZipFile(io.BytesIO(raw_zip))
    paths=[n for n in zf.namelist() if n.lower().endswith('.mat')]
    print('zip sha',zip_sha,'bytes',len(raw_zip),'mat paths',len(paths),paths[:5],flush=True)
    pat=re.compile(r'Subject(\d+)/a(6|8)t(\d+)\.mat$',re.I)
    wanted={}
    for p in paths:
        m=pat.search(p)
        if m: wanted.setdefault((int(m.group(2)),int(m.group(1))),[]).append((int(m.group(3)),p))
    for k in wanted: wanted[k]=[p for _,p in sorted(wanted[k])]
    print('wanted keys',len(wanted),sorted(wanted)[:6],flush=True)
    if len(wanted)!=28:
        raise RuntimeError(f'cles attendues 28, trouvees {len(wanted)}: {sorted(wanted)} exemples {paths[:10]}')
    series={}; file_sha={}
    for (act,subj),plist in sorted(wanted.items()):
        trials=[]
        for p in plist:
            raw=zf.read(p)
            file_sha[p]=hashlib.sha256(raw).hexdigest()
            mat=loadmat(io.BytesIO(raw))
            keys=[k for k in mat if not k.startswith('__')]
            sr=None
            for k in keys:
                v=mat[k]
                if isinstance(v,np.ndarray) and v.ndim==2 and v.shape[1]>=3 and np.issubdtype(v.dtype,np.number):
                    if k=='sensor_readings' or sr is None: sr=v
            if sr is None:
                raise RuntimeError(f'sensor_readings introuvable {p}: {keys}')
            acc=np.asarray(sr[:,:3],float)
            mag=np.sqrt((acc**2).sum(axis=1))
            trials.append(mag)
        series[(act,subj)]=trials
    def windows(act,subj,pas,n):
        need=n*pas; found=[]
        for mag in series.get((act,subj),[]):
            seg=mag[250:]
            start=0
            while start+need<=len(seg) and len(found)<2:
                cand=seg[start:start+need:pas][:n]
                if len(cand)==n and np.all(np.isfinite(cand)): found.append(cand)
                start+=256
            if len(found)>=2: break
        return found
    elig={}; tasks=[]
    for subj in range(1,15):
        ok=True; subj_tasks=[]; raisons=[]
        for level,act in enumerate((8,6)):
            for ci,(pas,n,bruit) in enumerate(CONDS):
                w=windows(act,subj,pas,n)
                if len(w)<2: ok=False; raisons.append(f'a{act} cellule{ci} fenetres={len(w)}'); continue
                for rep,x in enumerate(w):
                    subj_tasks.append((subj,ci,pas,n,bruit,level,rep,x.tolist()))
        elig[subj]={'eligible':ok,'raisons':raisons,
                    'n_essais_a8_sitting':len(series.get((8,subj),[])),
                    'n_essais_a6_running':len(series.get((6,subj),[])),
                    'longueurs_a8':[int(len(t)) for t in series.get((8,subj),[])],
                    'longueurs_a6':[int(len(t)) for t in series.get((6,subj),[])]}
        if ok: tasks+=subj_tasks
    cal_ok=[s for s in CAL if elig[s]['eligible']]; res_ok=[s for s in RES if elig[s]['eligible']]
    gate=bool(len(cal_ok)>=6 and len(res_ok)>=6)
    meta={'zip_url':zip_url,'zip_sha256':zip_sha,'zip_bytes':len(raw_zip),'fichiers_sha256':file_sha,
          'eligibilite':{str(k):v for k,v in elig.items()},
          'calibration_eligibles':cal_ok,'reserves_eligibles':res_ok,'porte_eligibilite':gate}
    json.dump(meta,open(meta_path,'w'),indent=1,ensure_ascii=False)
    print('ELIGIBILITE cal',cal_ok,'res',res_ok,'gate',gate,flush=True)
    if not gate:
        out={'protocole_sha256':open(OUT+'/PROTOCOLE_GELE.sha256').read().split()[0],
             'porte_eligibilite':{'calibration_eligibles':cal_ok,'reserves_eligibles':res_ok,'tenue':False},
             'mixes_calcules':False,'integration_justifiee':False,
             'aucune_moyenne_valeurs':True,'verdict_regime':None,'prediction':'NON_DEMONTREE'}
        json.dump(out,open(OUT+'/resultats.json','w'),indent=1,ensure_ascii=False)
        print(json.dumps(out,indent=1)); raise SystemExit(0)
    print('tasks',len(tasks),flush=True)
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows=list(ex.map(job,tasks,chunksize=8))
    with open(OUT+'/records.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
else:
    rows=[]
    with open(OUT+'/records.csv') as f:
        for r in csv.DictReader(f):
            for k in ('sujet','cellule','pas','n','niveau','replicat'): r[k]=int(float(r[k]))
            for k in ('bruit_ajoute','periodicite','bruit_mesure','lag1','entropie_spectrale'): r[k]=float(r[k])
            for k in NUM:
                try: r[k]=float(r[k]) if r[k] not in ('',None) else None
                except Exception: r[k]=None
            rows.append(r)
    meta=json.load(open(meta_path))
cal_ok=meta['calibration_eligibles']; res_ok=meta['reserves_eligibles']
cells_cal=signes_cells(rows,cal_ok); cells_res=signes_cells(rows,res_ok)
with open(OUT+'/cellules.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['groupe_partage','sujet','cellule','strate','pas','log2n','bruit_ajoute','periodicite','bruit_mesure','lag1','entropie_spectrale','estimateur','signe','reactif','effet'])
    for partage,cells in (('calibration',cells_cal),('reserve',cells_res)):
        for c in cells:
            for fld in NUM:
                s,r,e=c['signes'][fld]
                w.writerow([partage,c['groupe'],c['cellule'],strate(c),c['cond']['pas'],c['cond']['log2n'],c['cond']['bruit_ajoute'],c['cond']['periodicite'],c['cond']['bruit_mesure'],c['cond']['lag1'],c['cond']['entropie_spectrale'],fld,s,r,e])

selected_loc=[]
for a,b in itertools.combinations(NUM,2):
    for st in ('bruit0_perbas','bruit0_perhaut','bruitpos_perbas','bruitpos_perhaut'):
        rr=[c for c in cells_cal if strate(c)==st and c['signes'][a][1] and c['signes'][b][1] and c['signes'][a][0]!=0 and c['signes'][b][0]!=0]
        if len(rr)>=12:
            o=sum(c['signes'][a][0]==-c['signes'][b][0] for c in rr)
            if o/len(rr)>=0.75:
                selected_loc.append({'a':a,'b':b,'strate':st,'n_cal':len(rr),'opposees_cal':o,'proportion_cal':o/len(rr)})
P=eval_pairs(cells_res,selected_loc)
P['tenue']=bool(len(selected_loc)>=20 and P['sujets_evaluables']>=6 and P['cellules_evaluables']>=100
                 and P['proportion'] is not None and P['proportion']>=0.60
                 and P['gain_vs_hors_strate'] is not None and P['gain_vs_hors_strate']>=0.03)
out={'protocole_sha256':open(OUT+'/PROTOCOLE_GELE.sha256').read().split()[0],
 'domaine':'USC-HAD assis->course hanche avant droite 100 Hz',
 'porte_eligibilite':{'calibration_eligibles':cal_ok,'reserves_eligibles':res_ok,'tenue':True},
 'batteries':len(rows),'cellules_calibration':len(cells_cal),'cellules_reserve':len(cells_res),
 'calibration_locale_mixes':P,'integration_justifiee':bool(P['tenue']),
 'aucune_moyenne_valeurs':True,'verdict_regime':None,'prediction':'NON_DEMONTREE',
 'reference_4':'NON_DEMONTREE','tlog_loi':'NON_DEMONTREE'}
json.dump(out,open(OUT+'/resultats.json','w'),indent=1,ensure_ascii=False)
print(json.dumps({k:v for k,v in out.items() if k!='calibration_locale_mixes'},indent=1))
print(json.dumps({k:v for k,v in P.items() if k!='detail'},indent=1))
