import numpy as np, json, csv, os, hashlib, importlib.util, io, urllib.request, itertools, zipfile, datetime
from concurrent.futures import ProcessPoolExecutor
ROOT='/home/hatch/workspace/tlog-prive-niveau-superieur'
OUT=os.path.join(ROOT,'checkpoints/regle_future_vent_ndbc')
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
        seed=2026129601+subj*100000+ci*1000+level*100+rep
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


def fetch(url,timeout=300):
    import subprocess
    r=subprocess.run(['curl','-sL','--retry','6','--retry-delay','5','-A','tlog-research',url],capture_output=True,timeout=timeout)
    if r.returncode!=0 or not r.stdout: raise RuntimeError(('curl',r.returncode,url,r.stderr[:200]))
    return r.stdout
def head_ok(url):
    import subprocess
    r=subprocess.run(['curl','-sI','-A','tlog-research',url],capture_output=True,text=True,timeout=60)
    return ' 200' in r.stdout.splitlines()[0] if r.stdout else False

meta_path=OUT+'/ndbc_meta.json'
if not os.path.exists(OUT+'/records.csv'):
    import gzip, datetime
    os.makedirs(OUT+'/raw_tmp',exist_ok=True)
    reponses=[]
    st_url='https://www.ndbc.noaa.gov/data/stations/station_table.txt'
    local=OUT+'/raw_tmp/station_table.txt'
    raw=open(local,'rb').read() if os.path.exists(local) else fetch(st_url)
    if not os.path.exists(local): open(local,'wb').write(raw)
    reponses.append({'fichier':'station_table','url':st_url,'taille':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
    rows=[]
    for line in raw.decode('latin-1').splitlines():
        if line.startswith('#') or '|' not in line: continue
        p=line.split('|')
        if len(p)>=3: rows.append((p[0].strip(),p[2].strip()))
    buoy_all=sorted(s for s,t in rows if 'buoy' in t.lower() and 'dart' not in t.lower() and 'tsunami' not in t.lower())
    cman_all=sorted(s for s,t in rows if 'C-MAN' in t)
    print('metadata buoy',len(buoy_all),'cman',len(cman_all),flush=True)
    def presence(ids,label):
        kept=[]; checked=0
        for sid in ids:
            if len(kept)>=40: break
            checked+=1
            urls=[f'https://www.ndbc.noaa.gov/data/historical/stdmet/{sid}h{y}.txt.gz' for y in (2019,2020)]
            if all(head_ok(u) for u in urls): kept.append(sid)
        print(label,'presence checked',checked,'kept',len(kept),kept,flush=True)
        return kept,checked
    buoy,nb=presence(buoy_all,'buoy'); cman,nc=presence(cman_all,'cman')
    if len(buoy)<40 or len(cman)<40: raise RuntimeError(f'presence buoy={len(buoy)} cman={len(cman)}')
    stations=buoy[:20]+cman[:20]+buoy[20:40]+cman[20:40]
    types=['Buoy']*20+['C-MAN']*20+['Buoy']*20+['C-MAN']*20
    print('stations',list(zip(stations,types)),flush=True)
    series={}; fichiers_absents=[]; doublons=0
    for rang,sid in enumerate(stations,1):
        series[rang]={}
        for level,year in ((0,2019),(1,2020)):
            nh=8760 if year==2019 else 8784
            arr=np.full(nh,np.nan)
            url=f'https://www.ndbc.noaa.gov/data/historical/stdmet/{sid}h{year}.txt.gz'
            local=os.path.join(OUT,'raw_tmp',f'{sid}h{year}.txt.gz')
            try:
                raw=open(local,'rb').read() if os.path.exists(local) else fetch(url)
                if not os.path.exists(local): open(local,'wb').write(raw)
                reponses.append({'fichier':f'{sid}h{year}','url':url,'taille':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
                text=gzip.decompress(raw).decode('latin-1')
            except Exception as e:
                fichiers_absents.append({'station':sid,'annee':year,'erreur':str(e)[:200]})
                series[rang][level]=arr; continue
            lines=text.splitlines()
            header=None; iw=None
            for line in lines:
                if line.startswith('#YY') or line.startswith('#YYYY'):
                    header=line.lstrip('#').split()
                    if 'WSPD' in header: iw=header.index('WSPD')
                    continue
                if line.startswith('#') or not line.strip() or iw is None: continue
                p=line.split()
                if len(p)<=iw: continue
                try:
                    y,mo,d,h=int(p[0]),int(p[1]),int(p[2]),int(p[3])
                    if y!=year: continue
                    doy=datetime.date(y,mo,d).timetuple().tm_yday
                    hi=(doy-1)*24+h
                    if hi>=nh: continue
                    v=float(p[iw])
                except Exception:
                    continue
                if v>=99.0: continue
                if np.isfinite(arr[hi]): doublons+=1; continue
                arr[hi]=np.log1p(max(v,0.0))
            series[rang][level]=arr
            print(rang,sid,year,'finite',int(np.isfinite(arr).sum()),'/',nh,flush=True)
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
        elig[subj]={'eligible':ok,'raisons':raisons,'station':stations[subj-1],'type':types[subj-1],
                    'finite0':int(np.isfinite(series[subj][0]).sum()),'finite1':int(np.isfinite(series[subj][1]).sum())}
        if ok: tasks+=subj_tasks
    cal_ok=[s for s in CAL if elig[s]['eligible']]; res_ok=[s for s in RES if elig[s]['eligible']]
    gate=bool(len(cal_ok)>=34 and len(res_ok)>=34)
    meta={'source':'NOAA NDBC station_table + Historical Standard Meteorological Data stdmet WSPD',
          'reponses':reponses,'metadata_buoy':len(buoy_all),'metadata_cman':len(cman_all),
          'presence_checked_buoy':nb,'presence_checked_cman':nc,
          'stations_selectionnees':stations,'types':types,'fichiers_absents':fichiers_absents,'doublons_horodatage':doublons,
          'eligibilite':{str(k):v for k,v in elig.items()},
          'calibration_eligibles':cal_ok,'reserves_eligibles':res_ok,'porte_eligibilite':gate}
    json.dump(meta,open(meta_path,'w'),indent=1,ensure_ascii=False)
    print('ELIGIBILITE cal',len(cal_ok),'res',len(res_ok),'gate',gate,flush=True)
    if not gate:
        out={'protocole_sha256':open(OUT+'/PROTOCOLE_GELE.sha256').read().split()[0],
             'porte_eligibilite':{'calibration_eligibles':cal_ok,'reserves_eligibles':res_ok,'tenue':False},
             'mixes_calcules':False,'regle_future_testee':False,'integration_justifiee':False,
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
candidates=[]; selected_loc=[]
for a,b in itertools.combinations(NUM,2):
    for st in ('bruit0_perbas','bruit0_perhaut','bruitpos_perbas','bruitpos_perhaut'):
        rr=[c for c in cells_cal if strate(c)==st and c['signes'][a][1] and c['signes'][b][1] and c['signes'][a][0]!=0 and c['signes'][b][0]!=0]
        if len(rr)>=60:
            o=sum(c['signes'][a][0]==-c['signes'][b][0] for c in rr)
            candidates.append({'a':a,'b':b,'strate':st,'n_cal':len(rr),'opposees_cal':o,'proportion_cal':o/len(rr)})
            if o/len(rr)>=0.75:
                selected_loc.append({'a':a,'b':b,'strate':st,'n_cal':len(rr),'opposees_cal':o,'proportion_cal':o/len(rr)})
P=eval_pairs(cells_res,selected_loc)
n_cand=len(candidates); seuil_prop=0.03*n_cand
P['candidates_eligibles']=n_cand
P['seuil_proportion_3pct']=seuil_prop
P['proportion_candidates_selectionnees']=len(selected_loc)/n_cand if n_cand else None
cand_par_strate={}
for st in ('bruit0_perbas','bruit0_perhaut','bruitpos_perbas','bruitpos_perhaut'):
    cand_par_strate[st]={'candidates_eligibles':sum(1 for c in candidates if c['strate']==st),
                         'selections':sum(1 for s in selected_loc if s['strate']==st)}
P['candidates_par_strate']=cand_par_strate
commun=bool(P['sujets_evaluables']>=28 and P['cellules_evaluables']>=200
            and P['proportion'] is not None and P['proportion']>=0.60
            and P['gain_vs_hors_strate'] is not None and P['gain_vs_hors_strate']>=0.03)
P['tenue_regle_future']=bool(commun and len(selected_loc)>=10 and n_cand>0 and len(selected_loc)>=seuil_prop)
P['tenue_ancienne_regle_descriptif']=bool(commun and len(selected_loc)>=20)
per_type={}
for partage,cells in (('calibration',cells_cal),('reserve',cells_res)):
    for typ,rangs in (('Buoy',list(range(1,21))+list(range(41,61))),('C-MAN',list(range(21,41))+list(range(61,81)))):
        vals=[c['cond']['periodicite'] for c in cells if c['groupe'] in rangs]
        per_type[partage+'_'+typ]={'n_cellules':len(vals),'periodicite_mediane':float(np.median(vals)) if vals else None,
          'fraction_perhaut':float(np.mean([v>=0.10 for v in vals])) if vals else None}
out={'protocole_sha256':open(OUT+'/PROTOCOLE_GELE.sha256').read().split()[0],
 'porte_eligibilite':{'calibration_eligibles':cal_ok,'reserves_eligibles':res_ok,'tenue':True},
 'periodicite_par_type':per_type,
 'n_batteries':len(rows),'porte_complete_regle_future':P,
 'candidate_seulement_si_tenue':bool(P['tenue_regle_future']),
 'integration_justifiee':False,
 'aucune_moyenne_valeurs':True,'verdict_regime':None,'prediction':'NON_DEMONTREE'}
json.dump(out,open(OUT+'/resultats.json','w'),indent=1,ensure_ascii=False)
print(json.dumps({'eligibilite':out['porte_eligibilite'],'n_batteries':len(rows),'periodicite_par_type':per_type,
 'P':{k:P[k] for k in ('selections','candidates_eligibles','seuil_proportion_3pct','proportion_candidates_selectionnees','cellules_evaluables','opposees','proportion','hors_strate_proportion','gain_vs_hors_strate','sujets_evaluables','par_sujet','par_strate','candidates_par_strate','tenue_regle_future','tenue_ancienne_regle_descriptif')}},indent=1,ensure_ascii=False))
