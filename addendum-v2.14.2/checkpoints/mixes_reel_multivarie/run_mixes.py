import numpy as np, json, csv, os, hashlib, importlib.util, zipfile, io, urllib.request, itertools
from concurrent.futures import ProcessPoolExecutor
ROOT='/home/hatch/workspace/tlog-prive-niveau-superieur'
OUT=os.path.join(ROOT,'checkpoints/mixes_reel_multivarie')
PREV=os.path.join(ROOT,'checkpoints/conditions_signe_axe_fin_mixes')
spec=importlib.util.spec_from_file_location('mono',ROOT+'/monolith/TLog_Universel_Propre.py')
mono=importlib.util.module_from_spec(spec); spec.loader.exec_module(mono)
FAM={'C2_rugosite':mono.CHAMPS_BATTERIE_PAR_GROUPE['rugosite'],'C3_transition':mono.CHAMPS_BATTERIE_PAR_GROUPE['transition'],'C5_complexite':mono.CHAMPS_BATTERIE_PAR_GROUPE['complexite'],'C6_chaos':mono.CHAMPS_BATTERIE_PAR_GROUPE['chaos']}
FIELDS=[f for v in FAM.values() for f in v]; NUM=[f for f in FIELDS if f!='SpectralRegime']
CONDS=[(pas,n,b) for pas in (1,3) for n in (512,1024) for b in (0.0,0.5,1.5)]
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
        seed=2026126901+subj*100000+ci*1000+level*100+rep
        rng=np.random.default_rng(seed); x=x+bruit*(x.std()+1e-12)*rng.normal(size=len(x))
    b=mono.batterie_champs(x)
    row={'sujet':subj,'cellule':ci,'pas':pas,'n':n,'bruit_ajoute':bruit,'niveau':level,'replicat':rep}
    row.update(cond_mes(x))
    row.update({k:(float(v) if isinstance(v,(int,float)) and v==v else (v if isinstance(v,str) else None)) for k,v in b.items()})
    return row
def signes_cells(rows,group_key,groups):
    cells=[]
    for g in groups:
        for ci,(pas,n,bruit) in enumerate(CONDS):
            sub=[r for r in rows if r[group_key]==g and r['cellule']==ci]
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

# ---------- Bras 1 PAMAP2 ----------
URL='https://archive.ics.uci.edu/static/public/231/pamap2+physical+activity+monitoring.zip'
cache=os.path.join(OUT,'pamap2.zip')
if not os.path.exists(OUT+'/records_mixes_reel.csv'):
    if not os.path.exists(cache): urllib.request.urlretrieve(URL,cache)
    raw=open(cache,'rb').read(); zsha=hashlib.sha256(raw).hexdigest()
    z=zipfile.ZipFile(io.BytesIO(raw))
    inner=[n for n in z.namelist() if n.endswith('.zip')]
    if inner: z=zipfile.ZipFile(io.BytesIO(z.read(inner[0])))
    names=z.namelist()
    print('zip entries sample',names[:5],flush=True)
    tasks=[]; exclus=[]
    for subj in range(1,10):
        cand=[nm for nm in names if nm.endswith(f'Protocol/subject10{subj}.dat')]
        if not cand: exclus.append({'sujet':subj,'raison':'fichier absent'}); continue
        data=np.loadtxt(io.BytesIO(z.read(cand[0])))
        lab=data[:,1].astype(int)
        mag=np.sqrt((data[:,38:41]**2).sum(axis=1))  # cheville accel +-16g
        ok=True; subj_tasks=[]
        for level,L in enumerate((1,5)):
            idx=np.where(lab==L)[0]
            if len(idx)<1000+1024*3+512: ok=False; break
            seg=idx[1000:]  # etiquettes dans l'ordre, protocole gele
            for ci,(pas,n,bruit) in enumerate(CONDS):
                need=n*pas
                for rep in range(3):
                    start=rep*256
                    x=None
                    while start+need<=len(seg):
                        candx=mag[seg[start:start+need:pas]][:n]
                        if len(candx)==n and np.all(np.isfinite(candx)): x=candx; break
                        start+=256
                    if x is None: ok=False; break
                    subj_tasks.append((subj,ci,pas,n,bruit,level,rep,x.tolist()))
                if not ok: break
            if not ok: break
        if ok: tasks+=subj_tasks
        else: exclus.append({'sujet':subj,'raison':'segment lying/running insuffisant ou NaN'})
    print('tasks',len(tasks),'exclus',exclus,flush=True)
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows=list(ex.map(job,tasks,chunksize=8))
    with open(OUT+'/records_mixes_reel.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    json.dump({'zip_sha256':zsha,'exclus':exclus},open(OUT+'/pamap2_meta.json','w')); os.remove(cache)
else:
    rows=[]
    with open(OUT+'/records_mixes_reel.csv') as f:
        for r in csv.DictReader(f):
            for k in ('sujet','cellule','pas','n','niveau','replicat'): r[k]=int(float(r[k]))
            for k in ('bruit_ajoute','periodicite','bruit_mesure','lag1','entropie_spectrale'): r[k]=float(r[k])
            for k in NUM:
                try: r[k]=float(r[k]) if r[k] not in ('',None) else None
                except Exception: r[k]=None
            rows.append(r)
    meta=json.load(open(OUT+'/pamap2_meta.json')); zsha=meta['zip_sha256']; exclus=meta['exclus']
subjects=sorted(set(r['sujet'] for r in rows))
cells1=signes_cells(rows,'sujet',subjects)
prev=json.load(open(PREV+'/resultats.json'))
selected=[{'a':d['a'],'b':d['b'],'strate':d['strate']} for d in prev['porte_C_mixes_conditionnes']['detail']]
assert len(selected)==120
ev=opp=ev_all=opp_all=0; detail=[]; par_sujet={}
for s in selected:
    rr=[c for c in cells1 if strate(c)==s['strate'] and c['signes'][s['a']][1] and c['signes'][s['b']][1] and c['signes'][s['a']][0]!=0 and c['signes'][s['b']][0]!=0]
    o=sum(c['signes'][s['a']][0]==-c['signes'][s['b']][0] for c in rr)
    ev+=len(rr); opp+=o
    ra=[c for c in cells1 if c['signes'][s['a']][1] and c['signes'][s['b']][1] and c['signes'][s['a']][0]!=0 and c['signes'][s['b']][0]!=0]
    oa=sum(c['signes'][s['a']][0]==-c['signes'][s['b']][0] for c in ra)
    ev_all+=len(ra); opp_all+=oa
    detail.append({**s,'n_reel':len(rr),'opposees_reel':o})
    for c in rr:
        d=par_sujet.setdefault(c['groupe'],[0,0]); d[0]+=1; d[1]+=int(c['signes'][s['a']][0]==-c['signes'][s['b']][0])
P1={'sujets_reserves':subjects,'exclus':exclus,'zip_sha256':zsha,'n_batteries':len(rows),
 'paires_strates_figees':len(selected),'cellules_evaluables':ev,'opposees':opp,
 'proportion':opp/ev if ev else None,'hors_strate_proportion':opp_all/ev_all if ev_all else None,
 'hors_strate_evaluables':ev_all,
 'par_sujet':{str(k):{'evaluable':v[0],'opposees':v[1],'proportion':v[1]/v[0] if v[0] else None} for k,v in sorted(par_sujet.items())},
 'par_strate':{},'detail':detail}
for st in sorted(set(s['strate'] for s in selected)):
    dd=[d for d in detail if d['strate']==st]; e=sum(d['n_reel'] for d in dd); o=sum(d['opposees_reel'] for d in dd)
    P1['par_strate'][st]={'evaluable':e,'opposees':o,'proportion':o/e if e else None}
P1['tenue']=bool(ev>=30 and P1['proportion'] is not None and P1['proportion']>=0.60)
with open(OUT+'/cellules_mixes_reel.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['sujet','cellule','strate','pas','log2n','bruit_ajoute','periodicite','bruit_mesure','lag1','entropie_spectrale','estimateur','signe','reactif','effet'])
    for c in cells1:
        for fld in NUM:
            s,r,e=c['signes'][fld]
            w.writerow([c['groupe'],c['cellule'],strate(c),c['cond']['pas'],c['cond']['log2n'],c['cond']['bruit_ajoute'],c['cond']['periodicite'],c['cond']['bruit_mesure'],c['cond']['lag1'],c['cond']['entropie_spectrale'],fld,s,r,e])

# ---------- Bras 2 multivarie ----------
rowsA=[]
with open(PREV+'/records_conditions.csv') as f:
    for r in csv.DictReader(f):
        for k in ('cellule','pas','n','niveau','replicat'): r[k]=int(float(r[k]))
        for k in ('bruit_ajoute','periodicite','bruit_mesure','lag1','entropie_spectrale'): r[k]=float(r[k])
        for k in NUM:
            try: r[k]=float(r[k]) if r[k] not in ('',None) else None
            except Exception: r[k]=None
        rowsA.append(r)
CAL=['AR1','logistique','sinus_bruit','Lorenz']; RES=['Henon','MackeyGlass','fBm','double_puits']
# signes_cells groupe par systeme (split implicite par nom)
cells2=signes_cells(rowsA,'systeme',CAL+RES)
FEATS=['periodicite','bruit_mesure','lag1','entropie_spectrale','pas','log2n']
def X(cells): return np.array([[c['cond'][k] for k in FEATS] for c in cells],float)
def train_logreg(Xtr,ytr):
    mu,sd=Xtr.mean(0),Xtr.std(0)+1e-12
    Z=(Xtr-mu)/sd; Z=np.column_stack([np.ones(len(Z)),Z])
    w=np.zeros(Z.shape[1])
    for _ in range(2000):
        p=1/(1+np.exp(-Z@w))
        g=Z.T@(p-ytr)/len(ytr); g[1:]+=1.0*w[1:]/len(ytr)
        w-=0.5*g
    return w,mu,sd
def pred(model,Xte):
    w,mu,sd=model; Z=np.column_stack([np.ones(len(Xte)),(Xte-mu)/sd])
    return np.where(Z@w>=0,1,-1)
tot={'evaluable':0,'couvert':0,'correct':0,'baseline_correct_couvert':0}
fam_tot={fam:{'evaluable':0,'couvert':0,'correct':0,'baseline_correct_couvert':0} for fam in FAM}
par_est={}
for fam,fields in FAM.items():
    for fld in fields:
        if fld=='SpectralRegime': continue
        cc=[c for c in cells2 if c['groupe'] in CAL and c['signes'][fld][1] and c['signes'][fld][0]!=0]
        rr=[c for c in cells2 if c['groupe'] in RES and c['signes'][fld][1] and c['signes'][fld][0]!=0]
        maj=1 if sum(c['signes'][fld][0] for c in cc)>=0 else -1
        # LOSO
        loso_c=loso_n=0
        for held in CAL:
            tr=[c for c in cc if c['groupe']!=held]; te=[c for c in cc if c['groupe']==held]
            if len(tr)<10 or not te or len(set(c['signes'][fld][0] for c in tr))<2: continue
            m=train_logreg(X(tr),np.array([(c['signes'][fld][0]+1)//2 for c in tr],float))
            pr=pred(m,X(te))
            loso_c+=int(sum(pr[i]==te[i]['signes'][fld][0] for i in range(len(te)))); loso_n+=len(te)
        loso=loso_c/loso_n if loso_n else None
        abst=bool(len(cc)<20 or loso is None or loso<0.65)
        correct=base=0
        if not abst and rr:
            m=train_logreg(X(cc),np.array([(c['signes'][fld][0]+1)//2 for c in cc],float))
            pr=pred(m,X(rr))
            correct=int(sum(pr[i]==rr[i]['signes'][fld][0] for i in range(len(rr))))
            base=int(sum(maj==c['signes'][fld][0] for c in rr))
        couvert=0 if abst else len(rr)
        par_est[fld]={'famille':fam,'n_cal_reactif':len(cc),'n_res_reactif':len(rr),
          'loso_exactitude':loso,'loso_n':loso_n,'abstention':abst,'majoritaire_cal':maj,
          'correct_reserve':correct,'baseline_correct_reserve':base if not abst else None}
        for d in (tot,fam_tot[fam]):
            d['evaluable']+=len(rr); d['couvert']+=couvert; d['correct']+=correct
            d['baseline_correct_couvert']+=base if not abst else 0
def finalize(d):
    d=dict(d); d['couverture']=d['couvert']/d['evaluable'] if d['evaluable'] else None
    d['exactitude']=d['correct']/d['couvert'] if d['couvert'] else None
    d['baseline']=d['baseline_correct_couvert']/d['couvert'] if d['couvert'] else None
    d['gain']=(d['exactitude']-d['baseline']) if d['couvert'] else None
    return d
P2=finalize(tot)
P2['tenue']=bool(P2['couverture'] and P2['couverture']>=0.50 and P2['exactitude']>=0.65 and P2['gain']>=0.10)
out={'protocole_sha256':open(OUT+'/PROTOCOLE_GELE.sha256').read().split()[0],
 'porte_1_mixes_reel':P1,'porte_2_multivarie':P2,
 'par_famille_2':{k:finalize(v) for k,v in fam_tot.items()},'par_estimateur_2':par_est,
 'integration_justifiee':bool(P1['tenue'] and P2['tenue']),
 'aucune_moyenne_valeurs':True,'verdict_regime':None,'prediction':'NON_DEMONTREE'}
json.dump(out,open(OUT+'/resultats.json','w'),indent=1,ensure_ascii=False)
print(json.dumps({'P1':{k:P1[k] for k in ('sujets_reserves','exclus','n_batteries','cellules_evaluables','opposees','proportion','hors_strate_proportion','par_strate','par_sujet','tenue')},
 'P2':P2,'integration':out['integration_justifiee']},indent=1,ensure_ascii=False))
