import numpy as np, json, csv, os, hashlib, importlib.util, itertools, collections, math
from concurrent.futures import ProcessPoolExecutor
ROOT='/home/hatch/workspace/tlog-prive-niveau-superieur'
OUT=os.path.join(ROOT,'checkpoints/w_options')
spec=importlib.util.spec_from_file_location('mono',ROOT+'/monolith/TLog_Universel_Propre.py')
mono=importlib.util.module_from_spec(spec); spec.loader.exec_module(mono)
FAM={'C2_rugosite':mono.CHAMPS_BATTERIE_PAR_GROUPE['rugosite'],'C3_transition':mono.CHAMPS_BATTERIE_PAR_GROUPE['transition'],'C5_complexite':mono.CHAMPS_BATTERIE_PAR_GROUPE['complexite'],'C6_chaos':mono.CHAMPS_BATTERIE_PAR_GROUPE['chaos']}
FIELDS=[f for v in FAM.values() for f in v]; NUM=[f for f in FIELDS if f!='SpectralRegime']
EST_FAM={f:fam for fam,fs in FAM.items() for f in fs}

def load_cells(path):
    cells={}
    with open(path) as fh:
        for r in csv.DictReader(fh):
            key=(r['groupe_partage'],int(r['sujet']),int(r['cellule']))
            c=cells.setdefault(key,{'partage':r['groupe_partage'],'sujet':int(r['sujet']),'cellule':int(r['cellule']),
                'strate':r['strate'],'pas':int(r['pas']),'log2n':float(r['log2n']),'bruit_ajoute':float(r['bruit_ajoute']),
                'periodicite':float(r['periodicite']),'entropie_spectrale':float(r['entropie_spectrale']),
                'lag1':float(r['lag1']),'signes':{}})
            eff=float(r['effet']) if r['effet'] not in ('',None,'None') else None
            c['signes'][r['estimateur']]=(int(r['signe']),r['reactif'] in ('True','true','1'),eff)
    return list(cells.values())

def evaluable(c,a,b):
    sa,ra,_=c['signes'][a]; sb,rb,_=c['signes'][b]
    return ra and rb and sa!=0 and sb!=0

def opposite(c,a,b):
    return c['signes'][a][0]==-c['signes'][b][0]

def analyse_bras(nom,checkpoint,result_key):
    cells=load_cells(os.path.join(ROOT,'checkpoints',checkpoint,'cellules.csv'))
    res=json.load(open(os.path.join(ROOT,'checkpoints',checkpoint,'resultats.json')))
    selected=res[result_key]['detail']
    cal=[c for c in cells if c['partage']=='calibration']
    reserve=[c for c in cells if c['partage']=='reserve']
    # W2 redondance calibration
    eff={f:[] for f in NUM}
    for c in cal:
        for f in NUM:
            e=c['signes'][f][2]
            eff[f].append(e if e is not None and np.isfinite(e) else np.nan)
    poids_est={}
    for f in NUM:
        corrs=[]
        for g in NUM:
            if g==f: continue
            x=np.array(eff[f]); y=np.array(eff[g]); m=np.isfinite(x)&np.isfinite(y)
            if m.sum()>=10 and x[m].std()>0 and y[m].std()>0:
                corrs.append(abs(float(np.corrcoef(x[m],y[m])[0,1])))
        red=float(np.mean(corrs)) if corrs else 0.0
        poids_est[f]=1.0/(1.0+red)
    # W5 observabilite calibration
    obs={f:(np.mean([c['signes'][f][1] for c in cal]) if cal else 0.0) for f in NUM}
    # W6 support: cellules calibration par strate
    n_strate_cal=collections.Counter(c['strate'] for c in cal)
    schemes={k:[0.0,0.0] for k in ('W0','W1','W2','W3','W4','W5','W6','W7')}
    for s in selected:
        a,b,st=s['a'],s['b'],s['strate']
        for c in reserve:
            if c['strate']!=st or not evaluable(c,a,b): continue
            opp=1.0 if opposite(c,a,b) else 0.0
            n=int(round(2**c['log2n']))
            tau=1.0/(1.0-min(0.95,max(-0.95,c['lag1'])))
            weights={
                'W0':1.0,
                'W1':math.log(n*c['pas'])/math.log(1024),
                'W2':math.sqrt(poids_est[a]*poids_est[b]),
                'W3':min(1.0,max(0.05,c['entropie_spectrale'])),
                'W4':min(1.0,max(0.05,math.log1p(tau)/math.log(21))),
                'W5':math.sqrt(float(obs[a])*float(obs[b])),
                'W6':s['n_cal']/max(1,n_strate_cal[st]),
                'W7':float(s['proportion_cal']),
            }
            for k,w in weights.items():
                schemes[k][0]+=w; schemes[k][1]+=w*opp
    props={k:(v[1]/v[0] if v[0]>0 else None) for k,v in schemes.items()}
    poids_famille={}
    for fam in FAM:
        vals=[poids_est[f] for f in NUM if EST_FAM[f]==fam]
        poids_famille[fam]={'poids_moyen_descriptif':float(np.mean(vals)) if vals else None,'n_estimateurs':len(vals)}
    return {'bras':nom,'selections':len(selected),'proportions_ponderees':props,
            'gains_vs_W0':{k:(props[k]-props['W0'] if props[k] is not None else None) for k in props},
            'poids_estimateurs_W2':poids_est,'poids_famille_descriptif':poids_famille,
            'observabilite_W5':{k:float(v) for k,v in obs.items()}}

# ---- B. T_log(w) synthétique ----
def serie(famille,seed,n=8192):
    rng=np.random.default_rng(seed)
    if famille=='blanc':
        return rng.normal(size=n)
    if famille=='ar1_09':
        x=np.zeros(n); e=rng.normal(size=n)
        for i in range(1,n): x[i]=0.9*x[i-1]+e[i]
        return x
    if famille=='marche':
        return np.cumsum(rng.normal(size=n))
    if famille=='sinus_bruit':
        t=np.arange(n)
        return np.sin(2*np.pi*t/64.0)+rng.normal(size=n)
    raise ValueError(famille)

def d_echelles(x):
    out={}
    for w in (256,512,1024,2048):
        vals=[]
        for start in range(0,len(x)-w+1,w):
            # Champ CorrelationD2 seul requis par le protocole ;
            # egalite verifiee avec batterie_champs (meme fonction
            # correlation_d2 method A2, meme _safe) avant relance.
            try:
                v=mono.correlation_d2(np.asarray(x[start:start+w],float),method='A2')
            except Exception:
                v=None
            if isinstance(v,(int,float)) and np.isfinite(v): vals.append(float(v))
        out[w]=float(np.median(vals)) if vals else None
    return out

def dispersion(vals):
    v=np.array(vals,float); q=np.percentile(v,[25,75])
    return float((q[1]-q[0])/(np.median(np.abs(v))+1e-12))

def _d_job(args):
    fam,s=args
    return d_echelles(serie(fam,s))

def banc_tlog_w():
    familles=['blanc','ar1_09','marche','sinus_bruit']
    dc={}; detail={}
    jobs=[(fam,s) for fam in familles for s in list(range(2026129201,2026129221))+list(range(2026129301,2026129321))]
    cache_path=os.path.join(OUT,'cache_d.json')
    cache={}
    if os.path.exists(cache_path):
        brut=json.load(open(cache_path))
        cache={(k.split('|')[0],int(k.split('|')[1])):{int(w):v for w,v in d.items()} for k,d in brut.items()}
    manquants=[j for j in jobs if j not in cache]
    print('cache_d',len(cache),'manquants',len(manquants),flush=True)
    if manquants:
        with ProcessPoolExecutor(max_workers=2) as ex:
            for job,d in zip(manquants,ex.map(_d_job,manquants)):
                cache[job]=d
                brut={f'{fam}|{s}':{str(w):v for w,v in dd.items()} for (fam,s),dd in cache.items()}
                json.dump(brut,open(cache_path,'w'))
                print('cache_d',len(cache),'/',len(jobs),flush=True)
    for fam in familles:
        cal=[cache[(fam,s)] for s in range(2026129201,2026129221)]
        vals_dc=[d[2048] for d in cal if d[2048] is not None]
        dc[fam]=float(np.median(vals_dc)) if vals_dc else None
        rows=[]
        for s in range(2026129301,2026129321):
            d=cache[(fam,s)]
            if dc[fam] is None or any(d[w] is None for w in d): continue
            tlog=[(d[w]-dc[fam])*math.log(w) for w in (256,512,1024,2048)]
            brut=[d[w]-dc[fam] for w in (256,512,1024,2048)]
            rows.append({'graine':s,'d':{str(k):v for k,v in d.items()},
                         'dispersion_tlog_w':dispersion(tlog),'dispersion_brut':dispersion(brut)})
        detail[fam]={'d_c_calibration':dc[fam],'reserve':rows,
            'mediane_dispersion_tlog_w':float(np.median([r['dispersion_tlog_w'] for r in rows])) if rows else None,
            'mediane_dispersion_brut':float(np.median([r['dispersion_brut'] for r in rows])) if rows else None,
            'series_reserve_evaluables':len(rows),'series_calibration_dc':len(vals_dc)}
        detail[fam]['tenue_famille']=bool(rows and detail[fam]['mediane_dispersion_tlog_w']<detail[fam]['mediane_dispersion_brut'])
    pool_rows=[r for f in familles for r in detail[f]['reserve']]
    pool_t=float(np.median([r['dispersion_tlog_w'] for r in pool_rows])) if pool_rows else None
    pool_b=float(np.median([r['dispersion_brut'] for r in pool_rows])) if pool_rows else None
    tenue=bool(pool_rows and sum(detail[f]['tenue_famille'] for f in familles)>=3 and pool_t<pool_b)
    return {'familles':detail,'pool_mediane_tlog_w':pool_t,'pool_mediane_brut':pool_b,'tenue':tenue}

# ---- Amendement w_i intervalle ----
def integral(bornes,f):
    return float(sum(fi*math.log(bornes[i+1]/bornes[i]) for i,fi in enumerate(f)))

def banc_intervalle():
    rng=np.random.default_rng(2026129400)
    max_diff=0.0; naive_change=0; smooth_diffs=[]
    for _ in range(512):
        k=int(rng.integers(5,13))
        pas=np.exp(rng.uniform(math.log(0.05),math.log(0.8),size=k))
        bornes=np.concatenate([[1.0],np.cumprod(1.0+pas)])
        f=rng.normal(size=k)
        bornes_sub=[bornes[0]]; f_sub=[]
        for i in range(k):
            m=int(rng.integers(2,5))
            cuts=np.sort(rng.uniform(0,1,size=m-1))
            pts=[bornes[i]]+[bornes[i]*(bornes[i+1]/bornes[i])**c for c in cuts]+[bornes[i+1]]
            bornes_sub.extend(pts[1:]); f_sub.extend([f[i]]*m)
        bornes_sub=np.array(bornes_sub); f_sub=np.array(f_sub)
        diff=abs(integral(bornes_sub,f_sub)-integral(bornes,f))
        max_diff=max(max_diff,diff/(1+abs(integral(bornes,f))))
        if abs(np.mean(f_sub)-np.mean(f))>1e-9: naive_change+=1
        # f lisse sin(ln b), échantillonnée au milieu géométrique
        mid=np.sqrt(bornes[:-1]*bornes[1:]); fs=np.sin(np.log(mid))
        mid_sub=np.sqrt(bornes_sub[:-1]*bornes_sub[1:]); fs_sub=np.sin(np.log(mid_sub))
        smooth_diffs.append(abs(integral(bornes_sub,fs_sub)-integral(bornes,fs)))
    def decomp(dvals,dc=4.0):
        seq=[(d-dc)*math.log(2) for d in dvals]
        return {'sequence':seq,'T_plus':float(sum(v for v in seq if v>0)),
                'T_moins':float(sum(v for v in seq if v<0)),'net':float(sum(seq))}
    traj={'3_vers_5':decomp([3,5]),'5_vers_3':decomp([5,3]),'constant_4':decomp([4,4])}
    invariance=bool(max_diff<=1e-12)
    traj_ok=bool(abs(traj['3_vers_5']['net'])<=1e-12 and abs(traj['5_vers_3']['net'])<=1e-12
                 and abs(traj['constant_4']['net'])<=1e-12
                 and traj['3_vers_5']['T_plus']>0 and traj['3_vers_5']['T_moins']<0
                 and traj['5_vers_3']['T_plus']>0 and traj['5_vers_3']['T_moins']<0
                 and traj['constant_4']['T_plus']==0 and traj['constant_4']['T_moins']==0
                 and traj['3_vers_5']['sequence']==[-v for v in traj['5_vers_3']['sequence']])
    return {'grilles':512,'max_diff_relative_subdivision':float(max_diff),
            'invariance_tenue':invariance,'moyenne_naive_change':naive_change,
            'f_lisse_ecart_median_descriptif':float(np.median(smooth_diffs)),
            'f_lisse_ecart_max_descriptif':float(np.max(smooth_diffs)),
            'trajectoires':traj,'trajectoires_tenues':traj_ok}

def ambiguite_reel(checkpoint):
    cells=load_cells(os.path.join(ROOT,'checkpoints',checkpoint,'cellules.csv'))
    # d(w) depuis records: CorrelationD2, bruit 0, niveau 0, médiane par unité/échelle
    rec={}
    with open(os.path.join(ROOT,'checkpoints',checkpoint,'records.csv')) as fh:
        for r in csv.DictReader(fh):
            if float(r['bruit_ajoute'])!=0 or int(float(r['niveau']))!=0: continue
            w=int(float(r['n']))*int(float(r['pas']))
            if w not in (512,1024,2048): continue
            try: v=float(r['CorrelationD2'])
            except Exception: continue
            if np.isfinite(v):
                rec.setdefault((int(float(r['sujet'])),w),[]).append(v)
    # partage depuis cellules
    partage={c['sujet']:c['partage'] for c in cells}
    d={}
    for (sujet,w),vals in rec.items():
        d.setdefault(sujet,{})[w]=float(np.median(vals))
    cal_dc=[d[s][2048] for s in d if partage.get(s)=='calibration' and 2048 in d[s]]
    dc=float(np.median(cal_dc)) if cal_dc else None
    rows=[]
    for s in sorted(d):
        if partage.get(s)!='reserve' or not all(w in d[s] for w in (512,1024,2048)): continue
        seq=[(d[s][512]-dc)*math.log(2),(d[s][1024]-dc)*math.log(2)]
        tp=sum(v for v in seq if v>0); tm=sum(v for v in seq if v<0); net=tp+tm
        amb=bool(tp>0.01 and tm<-0.01 and abs(net)<=0.25*(tp-tm))
        rows.append({'unite':s,'d':{str(k):v for k,v in d[s].items()},'sequence':seq,
                     'T_plus':float(tp),'T_moins':float(tm),'net':float(net),'ambiguite_net_seul':amb})
    taux=float(np.mean([r['ambiguite_net_seul'] for r in rows])) if rows else None
    return {'d_c_calibration':dc,'unites_reservees_evaluables':len(rows),
            'ambiguites':int(sum(r['ambiguite_net_seul'] for r in rows)),
            'taux_ambiguite':taux,'detail':rows}

bras1=analyse_bras('electricite','calibration_locale_autre_nature_electricite','porte_complete_calibration_locale')
bras2=analyse_bras('parole','calibration_locale_reproduction_parole','porte_reproduction_locale')
schemes={}
for k in ('W1','W2','W3','W4','W5','W6','W7'):
    ok1=bool(bras1['proportions_ponderees'][k]>=0.60 and bras1['gains_vs_W0'][k]>=0.02)
    ok2=bool(bras2['proportions_ponderees'][k]>=0.60 and bras2['gains_vs_W0'][k]>=0.02)
    schemes[k]={'tenu_bras1':ok1,'tenu_bras2':ok2,'integration_justifiee':bool(ok1 and ok2)}
tlogw=banc_tlog_w()
intervalle=banc_intervalle()
amb1=ambiguite_reel('calibration_locale_autre_nature_electricite')
amb2=ambiguite_reel('calibration_locale_reproduction_parole')
intervalle['ambiguite_bras1']=amb1; intervalle['ambiguite_bras2']=amb2
intervalle['integration_justifiee']=bool(intervalle['invariance_tenue'] and intervalle['trajectoires_tenues']
    and amb1['taux_ambiguite'] is not None and amb1['taux_ambiguite']>=0.10
    and amb2['taux_ambiguite'] is not None and amb2['taux_ambiguite']>=0.10)
out={'protocole_sha256':open(OUT+'/PROTOCOLE_GELE_W.sha256').read().split()[0],
 'amendement_intervalle_sha256':open(OUT+'/AMENDEMENT_W_INTERVALLE.sha256').read().split()[0],
 'bras1_electricite':bras1,'bras2_parole':bras2,'schemes_ponderation':schemes,
 'tlog_w_synthetique':tlogw,'w_intervalle':intervalle,
 'aucune_moyenne_verdicts':True,'verdict_regime':None,'prediction':'NON_DEMONTREE'}
json.dump(out,open(OUT+'/resultats.json','w'),indent=1,ensure_ascii=False)
print(json.dumps({'bras1_props':bras1['proportions_ponderees'],'bras2_props':bras2['proportions_ponderees'],
 'schemes':schemes,'tlog_w_tenue':tlogw['tenue'],
 'tlog_w_pool':[tlogw['pool_mediane_tlog_w'],tlogw['pool_mediane_brut']],
 'intervalle':{k:intervalle[k] for k in ('max_diff_relative_subdivision','invariance_tenue','moyenne_naive_change','trajectoires_tenues','integration_justifiee')},
 'ambiguite':[amb1['taux_ambiguite'],amb2['taux_ambiguite']]},indent=1,ensure_ascii=False))
