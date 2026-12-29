import numpy as np, pandas as pd, json, os, re, hashlib
def roc_auc_score(y,s):
 y=np.asarray(y); s=np.asarray(s); pos=s[y==1]; neg=s[y==0]
 return float((np.sum(pos[:,None]>neg[None,:])+0.5*np.sum(pos[:,None]==neg[None,:]))/(len(pos)*len(neg)))
class StandardScaler:
 def fit(self,X): X=np.asarray(X,float); self.mu=np.mean(X,0); self.sd=np.std(X,0)+1e-9; return self
 def transform(self,X): return (np.asarray(X)-self.mu)/self.sd
class LogisticRegression:
 def __init__(self,max_iter=1000,C=1.0): pass
 def fit(self,X,y):
  X=np.asarray(X,float); y=np.asarray(y,float); self.w=np.zeros(X.shape[1]); self.b=0.0
  for it in range(2000):
   z=X@self.w+self.b; p=1/(1+np.exp(-z)); g=X.T@(p-y)/len(y)+0.01*self.w; gb=np.mean(p-y)
   self.w-=0.5*g; self.b-=0.5*gb
  return self
 def predict_proba(self,X):
  p=1/(1+np.exp(-(np.asarray(X)@self.w+self.b))); return np.c_[1-p,p]
root='/home/hatch/workspace/tlog-prive-niveau-superieur/checkpoints/bio_longitudinal_transversal'
sel=[('chb01','chb01_03.edf',2996,3036,'calibration'),('chb02','chb02_16+.edf',2972,3053,'calibration'),('chb03','chb03_04.edf',2162,2214,'calibration'),('chb05','chb05_13.edf',1086,1196,'calibration'),('chb08','chb08_02.edf',2670,2841,'reserve'),('chb09','chb09_08.edf',2951,3030,'reserve'),('chb11','chb11_92.edf',2695,2727,'reserve'),('chb13','chb13_19.edf',2077,2121,'reserve'),('chb14','chb14_04.edf',1372,1392,'reserve'),('chb18','chb18_29.edf',3477,3527,'reserve'),('chb19','chb19_29.edf',2964,3041,'reserve'),('chb22','chb22_20.edf',3367,3425,'reserve')]
rows=[]; events=[]
for subj,fn,on,en,split in sel:
 meta=open(f'{root}/data_raw/{fn.replace("+","plus")}.partial.meta').read()
 start_rec=int(re.search(r'start_rec=(\d+)',meta).group(1))
 data=open(f'{root}/data_raw/{fn.replace("+","plus")}.partial','rb').read()
 hb=int(data[184:192]); ns=int(data[252:256]); hdr=data[:hb]
 labels=[hdr[256+i*16:256+(i+1)*16].decode(errors='ignore').strip() for i in range(ns)]
 # fields offsets
 def fields(width,skip):
  off=256+ns*skip; return [hdr[off+i*width:off+(i+1)*width].decode(errors='ignore').strip() for i in range(ns)]
 physmin=np.array(fields(8,104),float); physmax=np.array(fields(8,112),float); digmin=np.array(fields(8,120),float); digmax=np.array(fields(8,128),float)
 off=256+216*ns; spr=np.array([int(hdr[off+i*8:off+(i+1)*8]) for i in range(ns)])
 raw=np.frombuffer(data[hb:],dtype='<i2')
 nrec=len(raw)//spr.sum(); raw=raw[:nrec*spr.sum()].reshape(nrec,-1)
 # deinterleave records: each record channels blocks
 chans=[]; pos=0
 # build time x channel for spr all 256 presumably
 X=np.empty((nrec*256,ns),dtype=np.float32)
 for c in range(ns):
  # records stride spr.sum, block offset sum spr[:c]
  blocks=raw[:,sum(spr[:c]):sum(spr[:c])+spr[c]]
  dig=blocks.reshape(-1).astype(float)
  X[:,c]=((dig-digmin[c])*(physmax[c]-physmin[c])/(digmax[c]-digmin[c])+physmin[c])
 keep=[i for i,l in enumerate(labels) if l.strip() not in ['','-','--'] and digmax[i]!=digmin[i] and not any(k in l.upper() for k in ['ECG','VNS','ANNOT'])]
 X=X[:,keep]; labs=[labels[i] for i in keep]
 events.append(dict(subject=subj,file=fn,split=split,onset_s=on,end_s=en,duration_s=en-on,channels=';'.join(labs),start_rec=start_rec))
 # windows relative onset 10s
 for rel in range(-600, en-on+300,10):
  a=int((on+rel-start_rec)*256); b=a+2560
  if a<0 or b>len(X): continue
  w=X[a:b].astype(float)
  if rel < -120: phase='far_pre'
  elif rel <0: phase='peri_pre'
  elif rel < en-on: phase='event'
  else: phase='post'
  rms=np.sqrt(np.mean(w*w,axis=0)); ll=np.mean(np.abs(np.diff(w,axis=0)),axis=0)
  # spectrum median channel aggregated via mean psd
  spec=np.abs(np.fft.rfft(w-w.mean(0),axis=0))**2; freqs=np.fft.rfftfreq(len(w),1/256)
  psd=spec.mean(1); m=(freqs>=0.5)&(freqs<=45); p=psd[m]/psd[m].sum(); sent=-(p*np.log(p+1e-15)).sum()/np.log(len(p))
  band=psd[(freqs>=4)&(freqs<=30)].sum()/psd[m].sum()
  mob=np.std(np.diff(w,axis=0),axis=0)/(np.std(w,axis=0)+1e-9)
  zcr=np.mean(np.diff(np.sign(w),axis=0)!=0,axis=0)
  rows.append(dict(subject=subj,file=fn,split=split,rel_start_s=rel,rel_end_s=rel+10,phase=phase,label_event=int(phase=='event'),log_rms=np.log(np.median(rms)+1e-9),log_line_length=np.log(np.median(ll)+1e-9),spectral_entropy=sent,band_ratio=band,hjorth_mobility=np.median(mob),zero_cross_rate=np.median(zcr),n_channels=len(keep)))
df=pd.DataFrame(rows); ev=pd.DataFrame(events)
feats=['log_rms','log_line_length','spectral_entropy','band_ratio','hjorth_mobility','zero_cross_rate']
prim=df[df.phase.isin(['far_pre','event'])].copy()
cal=prim[prim.split=='calibration']; res=prim[prim.split=='reserve']
sc=StandardScaler().fit(cal[feats]); clf=LogisticRegression(max_iter=1000,C=1.0).fit(sc.transform(cal[feats]),cal.label_event)
prim['score_longitudinal']=clf.predict_proba(sc.transform(prim[feats]))[:,1]
# transversal axis spectral entropy: direction chosen calibration AUC
def auc(y,s):
 try:return roc_auc_score(y,s)
 except:return np.nan
calp=prim[prim.split=='calibration']; resp=prim[prim.split=='reserve']
axis_dir=1 if auc(calp.label_event,calp.spectral_entropy)>=0.5 else -1
prim['axe_transversal']=axis_dir*prim.spectral_entropy
calp=prim[prim.split=='calibration']; resp=prim[prim.split=='reserve']
# threshold calibration Youden
ths=np.quantile(calp.axe_transversal,np.linspace(.05,.95,91)); best=max(ths,key=lambda t: ((calp.axe_transversal>=t)==calp.label_event.astype(bool)).mean())
prim['pred_transversal']=(prim.axe_transversal>=best).astype(int)
resp=prim[prim.split=='reserve']
res_out={}
res_out['n_calibration_windows']=len(calp); res_out['n_reserve_windows']=len(resp); res_out['n_reserve_event']=int(resp.label_event.sum()); res_out['n_reserve_far']=int((1-resp.label_event).sum())
res_out['auc_longitudinal_reserve']=auc(resp.label_event,resp.score_longitudinal)
res_out['auc_baseline_rms_reserve']=auc(resp.label_event,resp.log_rms if auc(calp.label_event,calp.log_rms)>=.5 else -resp.log_rms)
res_out['auc_baseline_line_reserve']=auc(resp.label_event,resp.log_line_length if auc(calp.label_event,calp.log_line_length)>=.5 else -resp.log_line_length)
res_out['auc_axe_transversal_reserve']=auc(resp.label_event,resp.axe_transversal)
res_out['axe_direction']=axis_dir; res_out['seuil_axe_calibration']=float(best)
res_out['specificite_transversal_reserve']=float(((resp.pred_transversal==0)&(resp.label_event==0)).sum()/max(1,(resp.label_event==0).sum()))
res_out['sensibilite_transversal_reserve']=float(((resp.pred_transversal==1)&(resp.label_event==1)).sum()/max(1,(resp.label_event==1).sum()))
# per subject AUC longitudinal/axis
per={}
for s,g in resp.groupby('subject'):
 if g.label_event.nunique()>1: per[s]=dict(n=len(g),event=int(g.label_event.sum()),auc_long=auc(g.label_event,g.score_longitudinal),auc_axis=auc(g.label_event,g.axe_transversal),auc_rms=auc(g.label_event,g.log_rms))
res_out['par_sujet_reserve']=per
res_out['longitudinal_tenu']=bool(res_out['auc_longitudinal_reserve']>=0.70 and res_out['auc_longitudinal_reserve']>=res_out['auc_baseline_rms_reserve']+0.03)
res_out['transversal_surpasser_temps']=bool(res_out['auc_axe_transversal_reserve']>=0.70 and res_out['auc_axe_transversal_reserve']>=res_out['auc_longitudinal_reserve']-0.02)
# merge scores back df
df=df.merge(prim[['subject','rel_start_s','score_longitudinal','axe_transversal','pred_transversal']],on=['subject','rel_start_s'],how='left')
df.to_csv(f'{root}/fenetres_longitudinal.csv',index=False)
snap=df[df.phase.isin(['far_pre','event'])].copy().sort_values(['split','axe_transversal']).drop(columns=['rel_start_s','rel_end_s'])
snap.insert(0,'rang_axe',range(len(snap))); snap.to_csv(f'{root}/snapshots_transversal.csv',index=False)
ev.to_csv(f'{root}/evenements.csv',index=False)
json.dump(res_out,open(f'{root}/resultats.json','w'),indent=2)
print(json.dumps(res_out,indent=2))
