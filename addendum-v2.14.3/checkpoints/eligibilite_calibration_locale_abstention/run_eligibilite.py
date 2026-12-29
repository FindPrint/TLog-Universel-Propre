import numpy as np, json, csv, os, hashlib, importlib.util, io, urllib.request, itertools, re, zipfile
from concurrent.futures import ProcessPoolExecutor
ROOT='/home/hatch/workspace/tlog-prive-niveau-superieur'
OUT=os.path.join(ROOT,'checkpoints/eligibilite_calibration_locale_abstention')
PREV=os.path.join(ROOT,'checkpoints/conditions_signe_axe_fin_mixes')
spec=importlib.util.spec_from_file_location('mono',ROOT+'/monolith/TLog_Universel_Propre.py')
mono=importlib.util.module_from_spec(spec); spec.loader.exec_module(mono)
FAM={'C2_rugosite':mono.CHAMPS_BATTERIE_PAR_GROUPE['rugosite'],'C3_transition':mono.CHAMPS_BATTERIE_PAR_GROUPE['transition'],'C5_complexite':mono.CHAMPS_BATTERIE_PAR_GROUPE['complexite'],'C6_chaos':mono.CHAMPS_BATTERIE_PAR_GROUPE['chaos']}
FIELDS=[f for v in FAM.values() for f in v]; NUM=[f for f in FIELDS if f!='SpectralRegime']
CONDS=[(pas,n,b) for pas in (1,2) for n in (512,1024) for b in (0.0,0.5,1.5)]
CAL=list(range(1,13)); RES=list(range(13,25))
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
        seed=2026127001+subj*100000+ci*1000+level*100+rep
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
meta_path=OUT+'/motionsense_meta.json'
if not os.path.exists(OUT+'/records.csv'):
    zip_url='https://raw.githubusercontent.com/mmalekzadeh/motion-sense/master/data/A_DeviceMotion_data.zip'
    raw_zip=urllib.request.urlopen(urllib.request.Request(zip_url,headers={'User-Agent':'tlog-research'}),timeout=300).read()
    zip_sha=hashlib.sha256(raw_zip).hexdigest()
    zf=zipfile.ZipFile(io.BytesIO(raw_zip))
    paths=[n for n in zf.namelist() if n.endswith('.csv')]
    print('zip sha',zip_sha,'csv paths',len(paths),paths[:3],flush=True)
    pat=re.compile(r'(sit|jog)_\d+/sub_(\d+)\.csv$')
    wanted={}
    for p in paths:
        m=pat.search(p)
        if m: wanted.setdefault((m.group(1),int(m.group(2))),[]).append(p)
    for k in wanted: wanted[k].sort()
    print('wanted keys',len(wanted),sorted(wanted)[:6],flush=True)
    series={}; file_sha={}
    for (act,subj),plist in sorted(wanted.items()):
        trials=[]
        for p in plist:
            raw=zf.read(p)
            file_sha[p]=hashlib.sha256(raw).hexdigest()
            lines=raw.decode('utf-8','replace').splitlines()
            header=[h.strip() for h in lines[0].split(',')]
            gi=[i for i,h in enumerate(header) if 'gravity' in h.lower()]
            ui=[i for i,h in enumerate(header) if 'useracceleration' in h.lower().replace('_','').replace('.','')]
            if len(gi)!=3 or len(ui)!=3:
                raise RuntimeError(f'colonnes introuvables {p}: {header}')
            data=np.loadtxt(io.StringIO('\n'.join(lines[1:])),delimiter=',')
            if data.ndim==1: data=data[None,:]
            tot=data[:,gi]+data[:,ui]
            mag=np.sqrt((tot**2).sum(axis=1))
            trials.append(mag)
        series[(act,subj)]=trials
    # éligibilité: longueurs/finitude seulement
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
    for subj in range(1,25):
        ok=True; subj_tasks=[]; raisons=[]
        for level,act in enumerate(('sit','jog')):
            for ci,(pas,n,bruit) in enumerate(CONDS):
                w=windows(act,subj,pas,n)
                if len(w)<2: ok=False; raisons.append(f'{act} cellule{ci} fenetres={len(w)}'); continue
                for rep,x in enumerate(w):
                    subj_tasks.append((subj,ci,pas,n,bruit,level,rep,x.tolist()))
        elig[subj]={'eligible':ok,'raisons':raisons,
                    'n_essais_sit':len(series.get(('sit',subj),[])),
                    'n_essais_jog':len(series.get(('jog',subj),[])),
                    'longueurs_sit':[int(len(t)) for t in series.get(('sit',subj),[])],
                    'longueurs_jog':[int(len(t)) for t in series.get(('jog',subj),[])]}
        if ok: tasks+=subj_tasks
    cal_ok=[s for s in CAL if elig[s]['eligible']]; res_ok=[s for s in RES if elig[s]['eligible']]
    gate=bool(len(cal_ok)>=10 and len(res_ok)>=10)
    meta={'zip_sha256':zip_sha,'fichiers_sha256':file_sha,'eligibilite':{str(k):v for k,v in elig.items()},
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

# Bras 1 mixes figés
prev=json.load(open(PREV+'/resultats.json'))
selected_fig=[{'a':d['a'],'b':d['b'],'strate':d['strate']} for d in prev['porte_C_mixes_conditionnes']['detail']]
assert len(selected_fig)==120
P1=eval_pairs(cells_res,selected_fig)
P1['tenue']=bool(P1['sujets_evaluables']>=8 and P1['cellules_evaluables']>=100 and P1['proportion'] is not None and P1['proportion']>=0.60)

# Bras 2 calibration locale
selected_loc=[]
for a,b in itertools.combinations(NUM,2):
    for st in ('bruit0_perbas','bruit0_perhaut','bruitpos_perbas','bruitpos_perhaut'):
        rr=[c for c in cells_cal if strate(c)==st and c['signes'][a][1] and c['signes'][b][1] and c['signes'][a][0]!=0 and c['signes'][b][0]!=0]
        if len(rr)>=20:
            o=sum(c['signes'][a][0]==-c['signes'][b][0] for c in rr)
            if o/len(rr)>=0.75:
                selected_loc.append({'a':a,'b':b,'strate':st,'n_cal':len(rr),'opposees_cal':o,'proportion_cal':o/len(rr)})
P2=eval_pairs(cells_res,selected_loc)
P2['tenue']=bool(len(selected_loc)>=20 and P2['sujets_evaluables']>=8 and P2['cellules_evaluables']>=100
                 and P2['proportion'] is not None and P2['proportion']>=0.60
                 and P2['gain_vs_hors_strate'] is not None and P2['gain_vs_hors_strate']>=0.03)

# Bras 3 couverture/abstention
FEATS=['periodicite','bruit_mesure','lag1','entropie_spectrale','pas','log2n']
def X(cells): return np.array([[c['cond'][k] for k in FEATS] for c in cells],float)
def train_logreg(Xtr,ytr):
    mu,sd=Xtr.mean(0),Xtr.std(0)+1e-12
    Z=np.column_stack([np.ones(len(Z0:= (Xtr-mu)/sd)),Z0])
    w=np.zeros(Z.shape[1])
    for _ in range(2000):
        p=1/(1+np.exp(-Z@w))
        g=Z.T@(p-ytr)/len(ytr); g[1:]+=1.0*w[1:]/len(ytr)
        w-=0.5*g
    return w,mu,sd
def pred(model,Xte):
    w,mu,sd=model; Z=np.column_stack([np.ones(len(Xte)),(Xte-mu)/sd])
    return np.where(Z@w>=0,1,-1)
est_info={}
for fam,fields in FAM.items():
    for fld in fields:
        if fld=='SpectralRegime': continue
        cc=[c for c in cells_cal if c['signes'][fld][1] and c['signes'][fld][0]!=0]
        rr=[c for c in cells_res if c['signes'][fld][1] and c['signes'][fld][0]!=0]
        maj=1 if cc and sum(c['signes'][fld][0] for c in cc)>=0 else -1
        loso_c=loso_n=0
        for held in cal_ok:
            tr=[c for c in cc if c['groupe']!=held]; te=[c for c in cc if c['groupe']==held]
            if len(tr)<10 or not te or len(set(c['signes'][fld][0] for c in tr))<2: continue
            m=train_logreg(X(tr),np.array([(c['signes'][fld][0]+1)//2 for c in tr],float))
            pr=pred(m,X(te))
            loso_c+=int(sum(pr[i]==te[i]['signes'][fld][0] for i in range(len(te)))); loso_n+=len(te)
        loso=loso_c/loso_n if loso_n else None
        correct=base=None
        if len(cc)>=20 and rr and len(set(c['signes'][fld][0] for c in cc))>=2:
            m=train_logreg(X(cc),np.array([(c['signes'][fld][0]+1)//2 for c in cc],float))
            pr=pred(m,X(rr))
            correct=int(sum(pr[i]==rr[i]['signes'][fld][0] for i in range(len(rr))))
            base=int(sum(maj==c['signes'][fld][0] for c in rr))
        est_info[fld]={'famille':fam,'n_cal_reactif':len(cc),'n_res_reactif':len(rr),
          'loso_exactitude':loso,'loso_n':loso_n,'majoritaire_cal':maj,
          'correct_reserve_si_couvert':correct,'baseline_correct_reserve_si_couvert':base}
def sweep(seuil):
    tot={'evaluable':0,'couvert':0,'correct':0,'baseline_correct_couvert':0,'estimateurs_couverts':0,'estimateurs_abstention':0}
    fam_tot={fam:{'evaluable':0,'couvert':0,'correct':0,'baseline_correct_couvert':0} for fam in FAM}
    for fld,info in est_info.items():
        abst=bool(info['n_cal_reactif']<20 or info['loso_exactitude'] is None or info['loso_exactitude']<seuil
                  or info['correct_reserve_si_couvert'] is None)
        couvert=0 if abst else info['n_res_reactif']
        correct=0 if abst else info['correct_reserve_si_couvert']
        base=0 if abst else info['baseline_correct_reserve_si_couvert']
        for d in (tot,fam_tot[info['famille']]):
            d['evaluable']+=info['n_res_reactif']; d['couvert']+=couvert
            d['correct']+=correct; d['baseline_correct_couvert']+=base
        tot['estimateurs_abstention' if abst else 'estimateurs_couverts']+=1
    def fin(d):
        d=dict(d); d['couverture']=d['couvert']/d['evaluable'] if d['evaluable'] else None
        d['exactitude']=d['correct']/d['couvert'] if d['couvert'] else None
        d['baseline']=d['baseline_correct_couvert']/d['couvert'] if d['couvert'] else None
        d['gain']=(d['exactitude']-d['baseline']) if d['couvert'] else None
        return d
    return fin(tot),{k:fin(v) for k,v in fam_tot.items()}
balayage={}
for seuil in (0.50,0.60,0.65,0.70,0.80):
    tot,fam=sweep(seuil); balayage[str(seuil)]={'total':tot,'par_famille':fam}
P3=dict(balayage['0.65']['total'])
P3['seuil_primaire']=0.65
P3['tenue']=bool(P3['couverture'] and P3['couverture']>=0.50 and P3['exactitude']>=0.65 and P3['gain']>=0.10)

out={'protocole_sha256':open(OUT+'/PROTOCOLE_GELE.sha256').read().split()[0],
 'porte_eligibilite':{'calibration_eligibles':cal_ok,'reserves_eligibles':res_ok,'tenue':True},
 'n_batteries':len(rows),
 'porte_1_mixes_figes':P1,'porte_2_calibration_locale':P2,
 'porte_3_couverture_abstention':P3,'balayage_seuils':balayage,
 'par_estimateur_3':est_info,
 'integration_justifiee':bool(P1['tenue'] and P2['tenue'] and P3['tenue']),
 'aucune_moyenne_valeurs':True,'verdict_regime':None,'prediction':'NON_DEMONTREE'}
json.dump(out,open(OUT+'/resultats.json','w'),indent=1,ensure_ascii=False)
print(json.dumps({'eligibilite':out['porte_eligibilite'],'n_batteries':len(rows),
 'P1':{k:P1[k] for k in ('selections','cellules_evaluables','opposees','proportion','hors_strate_proportion','sujets_evaluables','par_sujet','par_strate','tenue')},
 'P2':{k:P2[k] for k in ('selections','cellules_evaluables','opposees','proportion','hors_strate_proportion','gain_vs_hors_strate','sujets_evaluables','par_sujet','par_strate','tenue')},
 'P3':P3,'balayage':{k:v['total'] for k,v in balayage.items()},
 'integration':out['integration_justifiee']},indent=1,ensure_ascii=False))
