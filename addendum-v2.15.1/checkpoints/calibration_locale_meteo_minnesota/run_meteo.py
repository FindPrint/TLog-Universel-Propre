import numpy as np, json, csv, os, hashlib, importlib.util, io, urllib.request, itertools, re, zipfile
from concurrent.futures import ProcessPoolExecutor
ROOT='/home/hatch/workspace/tlog-prive-niveau-superieur'
OUT=os.path.join(ROOT,'checkpoints/calibration_locale_meteo_minnesota')
spec=importlib.util.spec_from_file_location('mono',ROOT+'/monolith/TLog_Universel_Propre.py')
mono=importlib.util.module_from_spec(spec); spec.loader.exec_module(mono)
FAM={'C2_rugosite':mono.CHAMPS_BATTERIE_PAR_GROUPE['rugosite'],'C3_transition':mono.CHAMPS_BATTERIE_PAR_GROUPE['transition'],'C5_complexite':mono.CHAMPS_BATTERIE_PAR_GROUPE['complexite'],'C6_chaos':mono.CHAMPS_BATTERIE_PAR_GROUPE['chaos']}
FIELDS=[f for v in FAM.values() for f in v]; NUM=[f for f in FIELDS if f!='SpectralRegime']
CONDS=[(pas,n,b) for pas in (1,2) for n in (512,1024) for b in (0.0,0.5,1.5)]
CAL=list(range(1,41)); RES=list(range(41,81))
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
        seed=2026129201+subj*100000+ci*1000+level*100+rep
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

# ---------- Acquisition + éligibilité (avant toute batterie) ----------
meta_path=OUT+'/meteo_meta.json'
if not os.path.exists(OUT+'/records.csv'):
    import datetime as dt
    meta_url='https://mesonet.agron.iastate.edu/geojson/network.py?network=MN_ASOS'
    req=urllib.request.Request(meta_url,headers={'User-Agent':'tlog-research'})
    raw_meta=urllib.request.urlopen(req,timeout=120).read()
    meta_sha=hashlib.sha256(raw_meta).hexdigest()
    feats=json.loads(raw_meta)['features']
    props=[f['properties'] for f in feats]
    cand=[q for q in props if q.get('online') and (q.get('archive_begin') or '9999')<='2013-04-01' and (q.get('archive_end') is None or q['archive_end']>='2014-04-01')]
    cand=sorted(cand,key=lambda q:q['sid'])[:80]
    if len(cand)<80: raise RuntimeError(f'candidates {len(cand)}')
    stations=[q['sid'] for q in cand]
    print('metadata sha',meta_sha,'size',len(raw_meta),'stations',stations,flush=True)
    # grille horaire UTC, niveau0 2013-04-01..2013-10-01, niveau1 ..2014-04-01
    t0=dt.datetime(2013,4,1,tzinfo=dt.timezone.utc); t1=dt.datetime(2013,10,1,tzinfo=dt.timezone.utc); t2=dt.datetime(2014,4,1,tzinfo=dt.timezone.utc)
    n0=int((t1-t0).total_seconds()//3600); n1=int((t2-t1).total_seconds()//3600)
    series={}; reponses=[]
    for rang,sid in enumerate(stations,1):
        url=('https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station='+sid+
             '&data=tmpf&year1=2013&month1=4&day1=1&year2=2014&month2=4&day2=1'
             '&tz=Etc%2FUTC&format=onlycomma&latlon=no&elev=no&missing=empty&trace=T&direct=no&report_type=3')
        req=urllib.request.Request(url,headers={'User-Agent':'tlog-research'})
        raw=urllib.request.urlopen(req,timeout=300).read()
        reponses.append({'station':sid,'rang':rang,'url':url,'taille':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
        arr0=np.full(n0,np.nan); arr1=np.full(n1,np.nan)
        lines=raw.decode('utf-8','replace').splitlines()
        for line in lines[1:]:
            parts=line.split(',')
            if len(parts)<3: continue
            try:
                ts=dt.datetime.strptime(parts[1].strip(),'%Y-%m-%d %H:%M').replace(tzinfo=dt.timezone.utc)
                v=float(parts[2])
            except Exception: continue
            if t0<=ts<t1:
                i=int((ts-t0).total_seconds()//3600)
                if np.isnan(arr0[i]): arr0[i]=v
            elif t1<=ts<t2:
                i=int((ts-t1).total_seconds()//3600)
                if np.isnan(arr1[i]): arr1[i]=v
        series[rang]={0:arr0,1:arr1}
        print(rang,sid,'obs0',int(np.isfinite(arr0).sum()),'/',n0,'obs1',int(np.isfinite(arr1).sum()),'/',n1,flush=True)
    np.savez_compressed(OUT+'/series.npz',**{f'{r}_{lv}':series[r][lv] for r in series for lv in (0,1)})
    def windows(subj,level,pas,n):
        need=n*pas; found=[]; seg=series[subj][level][250:]; start=0
        while start+need<=len(seg) and len(found)<2:
            candw=seg[start:start+need:pas][:n]
            if len(candw)==n and np.all(np.isfinite(candw)) and np.std(candw)>0: found.append(candw)
            start+=256
        return found
    elig={}; tasks=[]
    for subj in CAL+RES:
        ok=True; subj_tasks=[]; raisons=[]
        for level in (0,1):
            for ci,(pas,n,bruit) in enumerate(CONDS):
                w=windows(subj,level,pas,n)
                if len(w)<2: ok=False; raisons.append(f'niveau{level} cellule{ci} fenetres={len(w)}'); continue
                for rep,x in enumerate(w):
                    subj_tasks.append((subj,ci,pas,n,bruit,level,rep,x.tolist()))
        elig[subj]={'eligible':ok,'raisons':raisons,'station':stations[subj-1],
                    'obs_niveau0':int(np.isfinite(series[subj][0]).sum()),'obs_niveau1':int(np.isfinite(series[subj][1]).sum()),
                    'longueur0':n0,'longueur1':n1}
        if ok: tasks+=subj_tasks
    cal_ok=[s for s in CAL if elig[s]['eligible']]; res_ok=[s for s in RES if elig[s]['eligible']]
    gate=bool(len(cal_ok)>=34 and len(res_ok)>=34)
    meta={'metadata_url':meta_url,'metadata_sha256':meta_sha,'metadata_size':len(raw_meta),
          'stations_selectionnees':stations,'metadonnees_stations':cand,'reponses':reponses,
          'eligibilite':{str(k):v for k,v in elig.items()},
          'calibration_eligibles':cal_ok,'reserves_eligibles':res_ok,'porte_eligibilite':gate}
    json.dump(meta,open(meta_path,'w'),indent=1,ensure_ascii=False)
    print('ELIGIBILITE cal',len(cal_ok),cal_ok,'res',len(res_ok),res_ok,'gate',gate,flush=True)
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
        if len(rr)>=60:
            o=sum(c['signes'][a][0]==-c['signes'][b][0] for c in rr)
            if o/len(rr)>=0.75:
                selected_loc.append({'a':a,'b':b,'strate':st,'n_cal':len(rr),'opposees_cal':o,'proportion_cal':o/len(rr)})
P=eval_pairs(cells_res,selected_loc)
P['tenue']=bool(len(selected_loc)>=20 and P['sujets_evaluables']>=28 and P['cellules_evaluables']>=200
                 and P['proportion'] is not None and P['proportion']>=0.60
                 and P['gain_vs_hors_strate'] is not None and P['gain_vs_hors_strate']>=0.03)
out={'protocole_sha256':open(OUT+'/PROTOCOLE_GELE.sha256').read().split()[0],
 'porte_eligibilite':{'calibration_eligibles':cal_ok,'reserves_eligibles':res_ok,'tenue':True},
 'n_batteries':len(rows),'porte_complete_calibration_locale':P,
 'integration_justifiee':bool(P['tenue']),
 'aucune_moyenne_valeurs':True,'verdict_regime':None,'prediction':'NON_DEMONTREE'}
json.dump(out,open(OUT+'/resultats.json','w'),indent=1,ensure_ascii=False)
print(json.dumps({'eligibilite':out['porte_eligibilite'],'n_batteries':len(rows),
 'P':{k:P[k] for k in ('selections','cellules_evaluables','opposees','proportion','hors_strate_proportion','gain_vs_hors_strate','sujets_evaluables','par_sujet','par_strate','tenue')},
 'integration_bras1':out['integration_justifiee']},indent=1,ensure_ascii=False))
