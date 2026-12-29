import numpy as np, json, csv, os, hashlib, importlib.util, zipfile, io, urllib.request
from concurrent.futures import ProcessPoolExecutor
ROOT='/home/hatch/workspace/tlog-prive-niveau-superieur'
OUT=os.path.join(ROOT,'checkpoints/paires_reel_ordre_calibre')
spec=importlib.util.spec_from_file_location('mono',ROOT+'/monolith/TLog_Universel_Propre.py')
mono=importlib.util.module_from_spec(spec); spec.loader.exec_module(mono)
FAM={'C2_rugosite':mono.CHAMPS_BATTERIE_PAR_GROUPE['rugosite'],'C3_transition':mono.CHAMPS_BATTERIE_PAR_GROUPE['transition'],'C5_complexite':mono.CHAMPS_BATTERIE_PAR_GROUPE['complexite'],'C6_chaos':mono.CHAMPS_BATTERIE_PAR_GROUPE['chaos']}
FIELDS=[f for v in FAM.values() for f in v]
URL='https://archive.ics.uci.edu/static/public/319/mhealth+dataset.zip'
LABELS=[1,4,10,11]

def job(args):
    subj,level,win,x=args
    b=mono.batterie_champs(np.asarray(x,dtype=float))
    return subj,level,win,{k:(float(v) if isinstance(v,(int,float)) and v==v else (v if isinstance(v,str) else None)) for k,v in b.items()}

def spearman(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    ra=np.argsort(np.argsort(a)); rb=np.argsort(np.argsort(b))
    # average ranks for ties
    def avg(r,v):
        r=r.astype(float)
        for val in np.unique(v):
            m=v==val; r[m]=r[m].mean()
        return r
    ra,rb=avg(ra,a),avg(rb,b)
    if ra.std()==0 or rb.std()==0: return None
    return float(np.corrcoef(ra,rb)[0,1])

def main():
    cache=os.path.join(OUT,'mhealth.zip')
    if not os.path.exists(cache):
        urllib.request.urlretrieve(URL,cache)
    raw=open(cache,'rb').read(); zsha=hashlib.sha256(raw).hexdigest()
    z=zipfile.ZipFile(io.BytesIO(raw))
    tasks=[]; meta=[]
    for subj in range(1,11):
        name=[n for n in z.namelist() if n.endswith(f'mHealth_subject{subj}.log')][0]
        data=np.loadtxt(io.BytesIO(z.read(name)))
        mag=np.sqrt((data[:,5:8]**2).sum(axis=1)); lab=data[:,23].astype(int)
        for level,L in enumerate(LABELS):
            idx=np.where(lab==L)[0]
            # first contiguous segment
            breaks=np.where(np.diff(idx)>1)[0]
            seg=idx[:breaks[0]+1] if len(breaks) else idx
            seg=seg[250:]
            assert len(seg)>=4*512,(subj,L,len(seg))
            for w in range(4):
                tasks.append((subj,level,w,mag[seg[w*512:(w+1)*512]].tolist()))
                meta.append((subj,level,L,w))
    with ProcessPoolExecutor(max_workers=2) as ex:
        res=list(ex.map(job,tasks))
    rows=[]
    for (subj,level,win,b),(_,_,L,_) in zip(res,meta):
        r={'sujet':subj,'split':'calibration' if subj<=5 else 'reserve','niveau':level,'label':L,'fenetre':win}
        r.update(b); rows.append(r)
    with open(os.path.join(OUT,'records.csv'),'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    # medians per subject/level/field
    med={}
    for subj in range(1,11):
        for level in range(4):
            sel=[r for r in rows if r['sujet']==subj and r['niveau']==level]
            med[(subj,level)]={fld:(float(np.median([r[fld] for r in sel if isinstance(r[fld],(int,float))]))
                                    if any(isinstance(r[fld],(int,float)) for r in sel) else None) for fld in FIELDS}
    atlas=json.load(open(os.path.join(ROOT,'checkpoints/atlas_29_reactions/resultats.json')))
    consensus={k:v['signe'] for k,v in atlas['consensus'].items()}
    pairs=[(p['a'],p['b']) for p in atlas['paires_opposees']]
    def sign_subj(subj,fld):
        a,b=med[(subj,0)][fld],med[(subj,3)][fld]
        if a is None or b is None or b==a: return 0
        return 1 if b>a else -1
    cells=[]; per_pair={}; per_subj={}
    for subj in range(6,11):
        for a,b in pairs:
            sa,sb=sign_subj(subj,a),sign_subj(subj,b)
            if sa==0 or sb==0:
                cells.append({'sujet':subj,'a':a,'b':b,'evaluable':False}); continue
            conc=(sa==consensus[a] and sb==consensus[b])
            cells.append({'sujet':subj,'a':a,'b':b,'signe_a':sa,'signe_b':sb,'concordant':bool(conc),'evaluable':True})
            per_pair.setdefault(f'{a} <-> {b}',[]).append(bool(conc))
            per_subj.setdefault(subj,[]).append(bool(conc))
    ev=[c for c in cells if c['evaluable']]; conc=sum(c['concordant'] for c in ev)
    prop=conc/len(ev) if ev else None
    # onset order
    def onset(subj,fld):
        vals=[med[(subj,l)][fld] for l in range(4)]
        if any(v is None for v in vals): return None
        eff=vals[3]-vals[0]
        if eff==0: return None
        for l in range(4):
            if (vals[l]-vals[0])/eff>=0.5: return l
        return 3
    cal_on={}; res_on={}
    for fld in FIELDS:
        if fld=='SpectralRegime': continue
        c=[onset(s,fld) for s in range(1,6)]; r=[onset(s,fld) for s in range(6,11)]
        c=[x for x in c if x is not None]; r=[x for x in r if x is not None]
        if len(c)>=3 and len(r)>=3:
            cal_on[fld]=float(np.median(c)); res_on[fld]=float(np.median(r))
    common=sorted(set(cal_on)&set(res_on))
    rho=spearman([cal_on[f] for f in common],[res_on[f] for f in common]) if len(common)>=15 else None
    out={'protocole_sha256':open(os.path.join(OUT,'PROTOCOLE_GELE.sha256')).read().split()[0],
         'zip_sha256':zsha,'url':URL,'n_batteries':len(rows),
         'porte_paires':{'concordantes':conc,'cellules_evaluables':len(ev),'cellules_totales':len(cells),
                         'proportion':prop,'porte':0.60,'tenue':bool(prop is not None and prop>=0.60),
                         'par_sujet':{str(k):{'concordantes':sum(v),'n':len(v),'proportion':sum(v)/len(v)} for k,v in sorted(per_subj.items())},
                         'par_paire':{k:{'concordantes':sum(v),'n':len(v)} for k,v in sorted(per_pair.items())}},
         'porte_ordre':{'n_estimateurs':len(common),'spearman':rho,'porte':0.50,
                        'tenue':bool(rho is not None and rho>=0.50),
                        'onset_calibration':cal_on,'onset_reserve':res_on},
         'signes_reserve':{fld:{str(s):sign_subj(s,fld) for s in range(6,11)} for fld in FIELDS if fld!='SpectralRegime'},
         'consensus_atlas':consensus,'aucune_moyenne_valeurs':True,
         'verdict_regime':None,'prediction':'NON_DEMONTREE'}
    json.dump(out,open(os.path.join(OUT,'resultats.json'),'w'),indent=1,ensure_ascii=False)
    with open(os.path.join(OUT,'cellules_paires.csv'),'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['sujet','a','b','signe_a','signe_b','concordant','evaluable'],extrasaction='ignore')
        w.writeheader(); w.writerows(cells)
    print(json.dumps({'paires':out['porte_paires']['proportion'],out['porte_paires']['concordantes']:out['porte_paires']['cellules_evaluables'],
                      'ordre_rho':rho,'n_est':len(common),'zip':zsha[:12]},ensure_ascii=False))
if __name__=='__main__': main()
