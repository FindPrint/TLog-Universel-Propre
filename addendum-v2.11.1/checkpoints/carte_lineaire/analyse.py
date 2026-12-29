#!/usr/bin/env python3
import json, os, glob, itertools
import numpy as np
BASE=os.path.dirname(os.path.abspath(__file__))
FAM={"C2":["Higuchi","Katz","Petrosian","Sevcik","BoxCounting","DFA_Dim","PermutationEntropy"],
"C3":["CorrelationD2","InformationD1","TwoNN","VisibilityGraph","FisherInfo"],
"C5":["LevinaBickel","PCAIntrinsic95","LocalPCA","GraphDimension","MFA_Dim","LZ76_Witness"],
"C6":["SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw","SampleEn","MaxLyapunov","MultifractalDeltaAlpha","SingularityFmax"]}
ALL29=[f for v in FAM.values() for f in v]
DYN=["LINEAIRE","NON_LINEAIRE","MIXTE"]; OBS=["LINEAIRE","NON_LINEAIRE"]

def load(split):
    out=[]
    for p in sorted(glob.glob(os.path.join(BASE,"records",split+"_*.json"))):
        out.append(json.load(open(p)))
    return out

def feats(rec,fields,scale="meso"):
    d=rec["scales"][scale]["fields"]
    return np.array([d.get(f) if isinstance(d.get(f),(int,float)) else np.nan for f in fields],float)

class Centroid:
    def fit(self,X,y,labels):
        self.labels=labels; self.med=np.nanmedian(X,axis=0)
        q=np.nanpercentile(X,[25,75],axis=0); self.iqr=np.where(q[1]-q[0]>1e-9,q[1]-q[0],1.0)
        Z=self.tr(X); self.cent={l:Z[y==l].mean(axis=0) for l in labels}; return self
    def tr(self,X):
        X=np.where(np.isfinite(X),X,self.med); return np.clip((X-self.med)/self.iqr,-8,8)
    def pred_margin(self,X):
        Z=self.tr(X); ds=np.column_stack([np.sqrt(np.mean((Z-self.cent[l])**2,axis=1)) for l in self.labels])
        order=np.argsort(ds,axis=1); pred=np.array([self.labels[i] for i in order[:,0]])
        d1=ds[np.arange(len(ds)),order[:,0]]; d2=ds[np.arange(len(ds)),order[:,1]]
        margin=(d2-d1)/(d2+1e-12); return pred,margin,ds

def bal_acc(y,pred,labels):
    return float(np.mean([np.mean(pred[y==l]==l) if np.sum(y==l) else 0 for l in labels]))

def vote(preds,margins):
    # preds list arrays families
    out=[]; abst=0
    for i in range(len(preds[0])):
        votes=[p[i] for p in preds]
        counts={l:votes.count(l) for l in set(votes)}
        top=max(counts.values()); winners=[l for l,c in counts.items() if c==top]
        if len(winners)>1: out.append("ABSTENTION"); abst+=1
        else: out.append(winners[0])
    return np.array(out),abst/len(out)

def evaluate(train,test,fields_by_fam,scale="meso"):
    res={}
    for target,labels in [("dyn",DYN),("obs",OBS)]:
        ytr=np.array([r[target] for r in train]); yte=np.array([r[target] for r in test])
        fam_pred={}
        for fam,fields in fields_by_fam.items():
            Xtr=np.array([feats(r,fields,scale) for r in train]); Xte=np.array([feats(r,fields,scale) for r in test])
            clf=Centroid().fit(Xtr,ytr,labels); pred,margin,_=clf.pred_margin(Xte)
            fam_pred[fam]=pred
            res[f"{target}_{fam}"]={"bal_acc":bal_acc(yte,pred,labels),
                "acc":float(np.mean(pred==yte)),
                "confusion":{l:{p:int(np.sum((yte==l)&(pred==p))) for p in labels} for l in labels}}
        vp,abst=vote(list(fam_pred.values()),None)
        mask=vp!="ABSTENTION"
        res[f"{target}_vote_familles"]={"bal_acc_non_abstention":bal_acc(yte[mask],vp[mask],labels) if mask.any() else 0,
            "bal_acc_abstention_fausse":bal_acc(yte,vp,labels),"abstention":float(abst),
            "acc_non_abstention":float(np.mean(vp[mask]==yte[mask])) if mask.any() else 0,
            "confusion":{l:{p:int(np.sum((yte==l)&(vp==p))) for p in labels+["ABSTENTION"]} for l in labels},
            "_pred":vp.tolist()}
        # tous29 comparateur
        Xtr=np.array([feats(r,ALL29,scale) for r in train]); Xte=np.array([feats(r,ALL29,scale) for r in test])
        clf=Centroid().fit(Xtr,ytr,labels); pred,_,_=clf.pred_margin(Xte)
        res[f"{target}_tous29_comparateur"]={"bal_acc":bal_acc(yte,pred,labels)}
    return res

def auc(scores,y):
    # y bool
    order=np.argsort(scores); ranks=np.empty(len(scores)); ranks[order]=np.arange(1,len(scores)+1)
    # ties average approx ignore
    n1=y.sum(); n0=len(y)-n1
    return float((ranks[y].sum()-n1*(n1+1)/2)/(n1*n0)) if n1 and n0 else None

def main():
    train=load("connu"); test=load("reserve")
    assert len(train)==72 and len(test)==54,(len(train),len(test))
    out={"n_connu":len(train),"n_reserve":len(test),"champs29":ALL29,"familles":FAM}
    # principal meso, interactions echelles
    out["par_echelle"]={}
    for scale in ["micro","meso","macro"]:
        out["par_echelle"][scale]=evaluate(train,test,FAM,scale)
    principal=out["par_echelle"]["meso"]
    # estimateurs seuls meso dyn/obs
    seuls={}
    for f in ALL29:
        r=evaluate(train,test,{"seul":[f]},"meso")
        seuls[f]={"dyn_bal_acc":r["dyn_seul"]["bal_acc"],"obs_bal_acc":r["obs_seul"]["bal_acc"]}
    out["estimateurs_seuls_meso"]=dict(sorted(seuls.items(),key=lambda kv:-kv[1]["dyn_bal_acc"]))
    # C1 C4 directs
    def direct(rec,cls):
        d=rec["scales"]["meso"][cls.lower()]
        return np.array([v if isinstance(v,(int,float)) else np.nan for v in d.values()],float)
    for cls in ["C1","C4"]:
        for target,labels in [("dyn",DYN),("obs",OBS)]:
            Xtr=np.array([direct(r,cls) for r in train]); Xte=np.array([direct(r,cls) for r in test])
            clf=Centroid().fit(Xtr,np.array([r[target] for r in train]),labels)
            pred,_,_=clf.pred_margin(Xte)
            out[f"{cls}_{target}"]={"bal_acc":bal_acc(np.array([r[target] for r in test]),pred,labels)}
    # baseline lineaire
    bfields=["lag1","ar5_r2","diff_ratio","trend_slope","skew"]
    for target,labels in [("dyn",DYN),("obs",OBS)]:
        Xtr=np.array([[r["baselines"][f] for f in bfields] for r in train],float)
        Xte=np.array([[r["baselines"][f] for f in bfields] for r in test],float)
        clf=Centroid().fit(Xtr,np.array([r[target] for r in train]),labels); pred,_,_=clf.pred_margin(Xte)
        out[f"baseline_lineaire_{target}"]={"bal_acc":bal_acc(np.array([r[target] for r in test]),pred,labels),
            "confusion":{l:{p:int(np.sum((np.array([r[target] for r in test])==l)&(pred==p))) for p in labels} for l in labels}}
    # IAAFT score vote familles proportion |z|>2
    def iaaft_scores(records):
        scores=[]; fam_scores={f:[] for f in FAM}
        for r in records:
            real=r["scales"]["meso"]["fields"]; fam_props=[]
            for fam,fields in FAM.items():
                hits=0; tot=0
                for f in fields:
                    vals=[s.get(f) for s in r["iaaft_meso"] if isinstance(s.get(f),(int,float))]
                    rv=real.get(f)
                    if isinstance(rv,(int,float)) and len(vals)>=2:
                        med=np.median(vals); mad=np.median(np.abs(np.array(vals)-med))*1.4826+1e-9
                        z=abs(rv-med)/mad; hits+= z>2; tot+=1
                prop=hits/tot if tot else 0; fam_props.append(prop); fam_scores[fam].append(prop)
            scores.append(float(np.mean(fam_props)))  # score comparateur, vote familles ci-dessous aussi
        return np.array(scores),fam_scores
    sc,fam_sc=iaaft_scores(test)
    mask_obs=np.array([r["obs"]=="LINEAIRE" for r in test])
    y_nl=np.array([r["dyn"]!="LINEAIRE" for r in test])
    out["iaaft"]={"auc_dyn_nonlin_mixte_vs_lineaire_obs_lineaire":auc(sc[mask_obs],y_nl[mask_obs]),
        "auc_tous":auc(sc,y_nl),
        "score_median_par_dyn_obs":{d+"|"+o:float(np.median(sc[[i for i,r in enumerate(test) if r["dyn"]==d and r["obs"]==o]])) for d in DYN for o in OBS},
        "familles_score_median":{f:float(np.median(v)) for f,v in fam_sc.items()}}
    # portes
    dyn_vote=np.array(principal["dyn_vote_familles"]["_pred"]); obs_vote=np.array(principal["obs_vote_familles"]["_pred"])
    y_dyn=np.array([r["dyn"] for r in test]); y_obs=np.array([r["obs"] for r in test])
    lin_mask=(y_dyn=="LINEAIRE")&(dyn_vote!="ABSTENTION")
    faux=float(np.mean(dyn_vote[lin_mask]!="LINEAIRE")) if lin_mask.any() else 1
    cell_pred=np.array([a+"|"+b for a,b in zip(dyn_vote,obs_vote)])
    cell_true=np.array([a+"|"+b for a,b in zip(y_dyn,y_obs)])
    cell_acc=float(np.mean(cell_pred==cell_true))
    portes={
      "1_dyn_vote_bal_acc>=0.60":principal["dyn_vote_familles"]["bal_acc_non_abstention"]>=0.60,
      "2_vote>=baseline+0.05":principal["dyn_vote_familles"]["bal_acc_non_abstention"]>=out["baseline_lineaire_dyn"]["bal_acc"]+0.05,
      "3_faux_nonlin_sur_lineaire<=0.25":faux<=0.25,
      "4_abstention<=0.40":principal["dyn_vote_familles"]["abstention"]<=0.40,
      "5_obs_vote_bal_acc>=0.60":principal["obs_vote_familles"]["bal_acc_non_abstention"]>=0.60,
      "6_cellule6_acc>=0.45":cell_acc>=0.45,
      "7_iaaft_auc>=0.70":(out["iaaft"]["auc_dyn_nonlin_mixte_vs_lineaire_obs_lineaire"] or 0)>=0.70,
    }
    out["portes"]={"valeurs":{"dyn_bal_acc":principal["dyn_vote_familles"]["bal_acc_non_abstention"],
        "baseline_dyn":out["baseline_lineaire_dyn"]["bal_acc"],"faux_nonlin_lineaire":faux,
        "abstention":principal["dyn_vote_familles"]["abstention"],
        "obs_bal_acc":principal["obs_vote_familles"]["bal_acc_non_abstention"],
        "cellule6_acc":cell_acc,"iaaft_auc":out["iaaft"]["auc_dyn_nonlin_mixte_vs_lineaire_obs_lineaire"]},
        "tenues":portes,"toutes_tenues":bool(all(portes.values()))}
    # manquants par echelle
    out["manquants"]={}
    for scale in ["micro","meso","macro"]:
        tot=0; miss=0
        for r in train+test:
            for f in ALL29:
                tot+=1; miss+= not isinstance(r["scales"][scale]["fields"].get(f),(int,float))
        out["manquants"][scale]={"manquants":miss,"total":tot,"fraction":miss/tot}
    # accords familles meso dyn
    # retirer _pred avant ecriture? garder predictions reserve pour audit
    with open(os.path.join(BASE,"resultats.json"),"w") as f: json.dump(out,f,indent=1,ensure_ascii=False)
    print(json.dumps(out["portes"],indent=1,ensure_ascii=False))
    print("echelles dyn vote",{s:out["par_echelle"][s]["dyn_vote_familles"]["bal_acc_non_abstention"] for s in out["par_echelle"]})
    print("familles dyn",{f:principal[f"dyn_{f}"]["bal_acc"] for f in FAM})
    print("meilleurs seuls",list(out["estimateurs_seuls_meso"].items())[:5])

if __name__=="__main__": main()
