import numpy as np, json, csv, os, hashlib, importlib.util, zipfile, io, urllib.request, itertools
from concurrent.futures import ProcessPoolExecutor
ROOT='/home/hatch/workspace/tlog-prive-niveau-superieur'
OUT=os.path.join(ROOT,'checkpoints/conditions_signe_axe_fin_mixes')
spec=importlib.util.spec_from_file_location('mono',ROOT+'/monolith/TLog_Universel_Propre.py')
mono=importlib.util.module_from_spec(spec); spec.loader.exec_module(mono)
spec2=importlib.util.spec_from_file_location('atlas',ROOT+'/checkpoints/atlas_29_reactions/run_atlas.py')
atlas=importlib.util.module_from_spec(spec2); spec2.loader.exec_module(atlas)
FAM={'C2_rugosite':mono.CHAMPS_BATTERIE_PAR_GROUPE['rugosite'],'C3_transition':mono.CHAMPS_BATTERIE_PAR_GROUPE['transition'],'C5_complexite':mono.CHAMPS_BATTERIE_PAR_GROUPE['complexite'],'C6_chaos':mono.CHAMPS_BATTERIE_PAR_GROUPE['chaos']}
FIELDS=[f for v in FAM.values() for f in v]
NUM=[f for f in FIELDS if f!='SpectralRegime']
SYSTEMS={'calibration':[('AR1',0,.95),('logistique',3.4,4.0),('sinus_bruit',.05,2),('Lorenz',20,35)],
 'reserve':[('Henon',.8,1.4),('MackeyGlass',10,30),('fBm',.1,.9),('double_puits',.05,1.0)]}
CONDS=[(pas,n,bruit) for pas in (1,3) for n in (512,1024) for bruit in (0.0,0.5,1.5)]

def conditions_mesurees(x):
    x=np.asarray(x,float); xc=x-x.mean()
    p=np.abs(np.fft.rfft(xc))**2; p=p[1:]
    tot=p.sum()+1e-300; q=p/tot
    return {'periodicite':float(q.max()),'bruit_mesure':float(q[len(q)//2:].sum()),
      'lag1':float(np.corrcoef(x[:-1],x[1:])[0,1]) if x.std()>0 else 0.0,
      'entropie_spectrale':float(-(q*np.log(q+1e-300)).sum()/np.log(len(q)))}

def jobA(args):
    split,si,system,lo,hi,ci,pas,n,bruit,level,rep=args
    p=lo if level==0 else hi
    base=2026124901 if split=='calibration' else 2026125901
    seed=base+si*100000+ci*1000+level*100+rep
    x=atlas.gen(system,p,seed,n=n*pas)[::pas][:n]
    if bruit>0:
        rng=np.random.default_rng(seed+777)
        x=x+bruit*(x.std()+1e-12)*rng.normal(size=n)
    b=mono.batterie_champs(x)
    row={'split':split,'systeme':system,'cellule':ci,'pas':pas,'n':n,'bruit_ajoute':bruit,
         'niveau':level,'parametre':p,'replicat':rep,'graine':seed}
    row.update(conditions_mesurees(x))
    row.update({k:(float(v) if isinstance(v,(int,float)) and v==v else (v if isinstance(v,str) else None)) for k,v in b.items()})
    return row

def jobB(args):
    subj,level,label,win,x=args
    b=mono.batterie_champs(np.asarray(x,float))
    row={'sujet':subj,'split':'calibration' if subj<=5 else 'reserve','niveau':level,'label':label,'fenetre':win}
    row.update({k:(float(v) if isinstance(v,(int,float)) and v==v else (v if isinstance(v,str) else None)) for k,v in b.items()})
    return row

def spearman(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    def avg(v):
        r=np.argsort(np.argsort(v)).astype(float)
        for val in np.unique(v):
            m=v==val; r[m]=r[m].mean()
        return r
    ra,rb=avg(a),avg(b)
    if ra.std()==0 or rb.std()==0: return None
    return float(np.corrcoef(ra,rb)[0,1])

def med(vals):
    vals=[v for v in vals if isinstance(v,(int,float)) and np.isfinite(v)]
    return float(np.median(vals)) if vals else None

def main():
    # ---- Bras A ----
    jobs=[]
    for split,systems in SYSTEMS.items():
        for si,(system,lo,hi) in enumerate(systems):
            for ci,(pas,n,bruit) in enumerate(CONDS):
                for level in (0,1):
                    for rep in range(3):
                        jobs.append((split,si,system,lo,hi,ci,pas,n,bruit,level,rep))
    if os.path.exists(OUT+'/records_conditions.csv'):
        rowsA=[]
        with open(OUT+'/records_conditions.csv') as f:
            for r in csv.DictReader(f):
                for k in ('cellule','pas','n','niveau','replicat','graine'): r[k]=int(float(r[k]))
                for k in ('bruit_ajoute','parametre','periodicite','bruit_mesure','lag1','entropie_spectrale'): r[k]=float(r[k])
                for k in NUM:
                    try: r[k]=float(r[k]) if r[k] not in ('',None) else None
                    except Exception: r[k]=None
                rowsA.append(r)
        assert len(rowsA)==576, len(rowsA)
    else:
        with ProcessPoolExecutor(max_workers=2) as ex:
            rowsA=list(ex.map(jobA,jobs,chunksize=8))
        with open(OUT+'/records_conditions.csv','w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rowsA[0])); w.writeheader(); w.writerows(rowsA)
    # cellules: signe par estimateur
    cells=[]  # dict split,systeme,cellule,conditions..., signes{field:(signe,reactif,effet)}
    for split,systems in SYSTEMS.items():
        for system,lo,hi in systems:
            for ci,(pas,n,bruit) in enumerate(CONDS):
                sub=[r for r in rowsA if r['split']==split and r['systeme']==system and r['cellule']==ci]
                low=[r for r in sub if r['niveau']==0]; high=[r for r in sub if r['niveau']==1]
                cond={k:med([r[k] for r in low]) for k in ('periodicite','bruit_mesure','lag1','entropie_spectrale')}
                cond.update({'pas':pas,'log2n':float(np.log2(n)),'bruit_ajoute':bruit})
                signes={}
                for fld in NUM:
                    ml,mh=med([r[fld] for r in low]),med([r[fld] for r in high])
                    if ml is None or mh is None:
                        signes[fld]=(0,False,None); continue
                    dev=[]
                    for grp,m in ((low,ml),(high,mh)):
                        dev += [abs(r[fld]-m) for r in grp if isinstance(r[fld],(int,float)) and np.isfinite(r[fld])]
                    noise=1.4826*(np.median(dev) if dev else 0)+1e-12
                    eff=(mh-ml)/noise
                    signes[fld]=(int(np.sign(mh-ml)),bool(abs(eff)>=0.75),float(eff))
                cells.append({'split':split,'systeme':system,'cellule':ci,'cond':cond,'signes':signes})
    FEATS=['periodicite','bruit_mesure','lag1','entropie_spectrale','pas','log2n']
    cal=[c for c in cells if c['split']=='calibration']; res=[c for c in cells if c['split']=='reserve']
    par_est={}
    tot={'evaluable':0,'couvert':0,'correct':0,'baseline_correct_couvert':0}
    fam_tot={fam:{'evaluable':0,'couvert':0,'correct':0,'baseline_correct_couvert':0} for fam in FAM}
    for fam,fields in FAM.items():
        for fld in fields:
            if fld=='SpectralRegime': continue
            cc=[c for c in cal if c['signes'][fld][1] and c['signes'][fld][0]!=0]
            rr=[c for c in res if c['signes'][fld][1] and c['signes'][fld][0]!=0]
            maj=1 if sum(c['signes'][fld][0] for c in cc)>=0 else -1
            best=None
            for feat in FEATS:
                vals=sorted(set(c['cond'][feat] for c in cc))
                for t in [(vals[i]+vals[i+1])/2 for i in range(len(vals)-1)]:
                    left=[c for c in cc if c['cond'][feat]<=t]; right=[c for c in cc if c['cond'][feat]>t]
                    if len(left)<8 or len(right)<8: continue
                    for sl,sr in ((1,-1),(-1,1)):
                        acc=(sum(c['signes'][fld][0]==sl for c in left)+sum(c['signes'][fld][0]==sr for c in right))/len(cc)
                        if best is None or acc>best['acc_cal']:
                            best={'feature':feat,'seuil':float(t),'signe_gauche':sl,'signe_droite':sr,'acc_cal':float(acc)}
            abstain = best is None or best['acc_cal']<0.65
            correct=base_correct=0
            if not abstain:
                for c in rr:
                    pred=best['signe_gauche'] if c['cond'][best['feature']]<=best['seuil'] else best['signe_droite']
                    correct+=int(pred==c['signes'][fld][0]); base_correct+=int(maj==c['signes'][fld][0])
            par_est[fld]={'famille':fam,'n_cal_reactif':len(cc),'n_res_reactif':len(rr),
              'majoritaire_cal':maj,'souche':best,'abstention':bool(abstain),
              'correct_reserve':correct if not abstain else None,
              'baseline_correct_reserve':base_correct if not abstain else None}
            for d in (tot,fam_tot[fam]):
                d['evaluable']+=len(rr)
                if not abstain:
                    d['couvert']+=len(rr); d['correct']+=correct; d['baseline_correct_couvert']+=base_correct
    def summar(d):
        cov=d['couvert']/d['evaluable'] if d['evaluable'] else None
        acc=d['correct']/d['couvert'] if d['couvert'] else None
        base=d['baseline_correct_couvert']/d['couvert'] if d['couvert'] else None
        return {**d,'couverture':cov,'exactitude':acc,'baseline':base,
                'gain':(acc-base) if acc is not None and base is not None else None}
    A=summar(tot); A_fam={k:summar(v) for k,v in fam_tot.items()}
    A['tenue']=bool(A['couverture'] is not None and A['couverture']>=0.50 and A['exactitude']>=0.65 and A['gain']>=0.10)
    # ---- Bras C ----
    def strate(c):
        return f"bruit{'0' if c['cond']['bruit_ajoute']==0 else 'pos'}_per{'bas' if c['cond']['periodicite']<0.10 else 'haut'}"
    selected=[]
    for a,b in itertools.combinations(NUM,2):
        for st in sorted(set(strate(c) for c in cal)):
            cc=[c for c in cal if strate(c)==st and c['signes'][a][1] and c['signes'][b][1]
                and c['signes'][a][0]!=0 and c['signes'][b][0]!=0]
            if len(cc)>=8:
                opp=sum(c['signes'][a][0]==-c['signes'][b][0] for c in cc)
                if opp/len(cc)>=0.75:
                    selected.append({'a':a,'b':b,'strate':st,'n_cal':len(cc),'opposees_cal':opp})
    ev=opp=0; ev_all=opp_all=0; detail=[]
    for s in selected:
        rr=[c for c in res if strate(c)==s['strate'] and c['signes'][s['a']][1] and c['signes'][s['b']][1]
            and c['signes'][s['a']][0]!=0 and c['signes'][s['b']][0]!=0]
        o=sum(c['signes'][s['a']][0]==-c['signes'][s['b']][0] for c in rr)
        ev+=len(rr); opp+=o
        ra=[c for c in res if c['signes'][s['a']][1] and c['signes'][s['b']][1]
            and c['signes'][s['a']][0]!=0 and c['signes'][s['b']][0]!=0]
        oa=sum(c['signes'][s['a']][0]==-c['signes'][s['b']][0] for c in ra)
        ev_all+=len(ra); opp_all+=oa
        detail.append({**s,'n_reserve':len(rr),'opposees_reserve':o})
    C={'paires_strates_selectionnees':len(selected),'cellules_reserve_evaluables':ev,
       'opposees_reserve':opp,'proportion':opp/ev if ev else None,
       'hors_strate_proportion':opp_all/ev_all if ev_all else None,
       'hors_strate_evaluables':ev_all,'detail':detail}
    C['tenue']=bool(ev>=30 and C['proportion'] is not None and C['proportion']>=0.60)
    # cellules csv
    with open(OUT+'/cellules_signes.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['split','systeme','cellule','pas','log2n','bruit_ajoute','periodicite','bruit_mesure','lag1','entropie_spectrale','estimateur','signe','reactif','effet'])
        for c in cells:
            for fld in NUM:
                s,r,e=c['signes'][fld]
                w.writerow([c['split'],c['systeme'],c['cellule'],c['cond']['pas'],c['cond']['log2n'],c['cond']['bruit_ajoute'],
                            c['cond']['periodicite'],c['cond']['bruit_mesure'],c['cond']['lag1'],c['cond']['entropie_spectrale'],fld,s,r,e])
    # ---- Bras B ----
    URL='https://archive.ics.uci.edu/static/public/319/mhealth+dataset.zip'
    cache=os.path.join(OUT,'mhealth.zip')
    if not os.path.exists(cache): urllib.request.urlretrieve(URL,cache)
    raw=open(cache,'rb').read(); zsha=hashlib.sha256(raw).hexdigest()
    z=zipfile.ZipFile(io.BytesIO(raw))
    LABELS=[3,2,1,4,5,10,11]
    tasks=[]
    for subj in range(1,11):
        name=[n for n in z.namelist() if n.endswith(f'mHealth_subject{subj}.log')][0]
        data=np.loadtxt(io.BytesIO(z.read(name)))
        mag=np.sqrt((data[:,5:8]**2).sum(axis=1)); lab=data[:,23].astype(int)
        for level,L in enumerate(LABELS):
            idx=np.where(lab==L)[0]
            seg=idx[250:]  # amendement B 8ea7e48b: etiquettes dans l'ordre
            assert len(seg)>=4*512,(subj,L,len(seg))
            for w_ in range(4):
                tasks.append((subj,level,L,w_,mag[seg[w_*512:(w_+1)*512]].tolist()))
    with ProcessPoolExecutor(max_workers=2) as ex:
        rowsB=list(ex.map(jobB,tasks,chunksize=8))
    os.remove(cache)
    with open(OUT+'/records_axe_fin.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rowsB[0])); w.writeheader(); w.writerows(rowsB)
    medB={}
    for subj in range(1,11):
        for level in range(7):
            sel=[r for r in rowsB if r['sujet']==subj and r['niveau']==level]
            medB[(subj,level)]={fld:med([r[fld] for r in sel]) for fld in FIELDS}
    def onset(subj,fld):
        vals=[medB[(subj,l)][fld] for l in range(7)]
        if any(v is None for v in vals): return None
        eff=vals[6]-vals[0]
        if eff==0: return None
        for l in range(7):
            if (vals[l]-vals[0])/eff>=0.5: return l
        return 6
    cal_on={}; res_on={}
    for fld in NUM:
        c=[onset(s,fld) for s in range(1,6)]; r=[onset(s,fld) for s in range(6,11)]
        c=[x for x in c if x is not None]; r=[x for x in r if x is not None]
        if len(c)>=3 and len(r)>=3:
            cal_on[fld]=float(np.median(c)); res_on[fld]=float(np.median(r))
    common=sorted(set(cal_on)&set(res_on))
    rho=spearman([cal_on[f] for f in common],[res_on[f] for f in common]) if len(common)>=15 else None
    res_vals=[res_on[f] for f in common]
    distinct=len(set(res_vals))
    modal=max((res_vals.count(v) for v in set(res_vals)),default=0)
    mae=float(np.median([abs(cal_on[f]-res_on[f]) for f in common])) if common else None
    B={'labels':LABELS,'n_batteries':len(rowsB),'zip_sha256':zsha,'url':URL,
       'n_estimateurs':len(common),'spearman':rho,'onsets_distincts_reserve':distinct,
       'part_modale_reserve':modal/len(common) if common else None,
       'erreur_absolue_mediane_onset':mae,'onset_calibration':cal_on,'onset_reserve':res_on}
    B['tenue']=bool(rho is not None and rho>=0.50 and distinct>=4 and B['part_modale_reserve']<=0.50 and mae is not None and mae<=1.0)
    out={'protocole_sha256':open(OUT+'/PROTOCOLE_GELE.sha256').read().split()[0],
         'n_batteries_conditions':len(rowsA),'porte_A_conditions_signe':A,'par_famille_A':A_fam,
         'par_estimateur_A':par_est,'porte_B_axe_fin':B,'porte_C_mixes_conditionnes':C,
         'integration_justifiee':bool(A['tenue'] and C['tenue']),
         'aucune_moyenne_valeurs':True,'verdict_regime':None,'prediction':'NON_DEMONTREE'}
    json.dump(out,open(OUT+'/resultats.json','w'),indent=1,ensure_ascii=False)
    print(json.dumps({'A':A,'B':{k:B[k] for k in ('spearman','onsets_distincts_reserve','part_modale_reserve','erreur_absolue_mediane_onset','tenue','n_estimateurs')},
                      'C':{k:C[k] for k in ('paires_strates_selectionnees','cellules_reserve_evaluables','proportion','hors_strate_proportion','tenue')},
                      'integration':out['integration_justifiee']},indent=1,ensure_ascii=False))
if __name__=='__main__': main()
