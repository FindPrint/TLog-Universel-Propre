#!/usr/bin/env python3
"""Carte lineaire/non-lineaire/mixte C1-C8. Protocole gele avant calcul."""
import hashlib, importlib.util, json, os, sys, time
import numpy as np
from multiprocessing import Pool

BASE = os.path.dirname(os.path.abspath(__file__))
MONO = "/home/hatch/workspace/tlog-prive-niveau-superieur/monolith/TLog_Universel_Propre.py"
N = 3200

def load_mono():
    spec = importlib.util.spec_from_file_location("mono_carte", MONO)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def std(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (x - x.mean()) / (x.std() + 1e-12)

def ar(rng, coefs, n=N+1000, innov=None):
    p = len(coefs); x = np.zeros(n); e = rng.normal(size=n) if innov is None else innov
    for t in range(p, n): x[t] = sum(coefs[i]*x[t-1-i] for i in range(p)) + e[t]
    return x[1000:]

def spectral_noise(rng, beta, n=N):
    f = np.fft.rfftfreq(n); f[0] = f[1]
    amp = f**(-beta/2); ph = rng.uniform(0, 2*np.pi, len(f))
    return np.fft.irfft(amp*np.exp(1j*ph), n=n)

def lorenz(rng, n=N):
    dt=0.01; x,y,z = rng.normal(scale=.1,size=3)+np.array([1.,1.,20.]); out=[]
    for i in range(n*5+5000):
        dx=10*(y-x); dy=x*(28-z)-y; dz=x*y-8/3*z
        x+=dt*dx; y+=dt*dy; z+=dt*dz
        if i>=5000 and i%5==0: out.append(x)
    return np.array(out[:n])

def rossler(rng, n=N):
    dt=0.02; x,y,z = np.array([1.,1.,0.])+rng.normal(scale=.05,size=3); out=[]
    for i in range(n*5+5000):
        dx=-y-z; dy=x+0.2*y; dz=0.2+z*(x-5.7)
        x+=dt*dx; y+=dt*dy; z+=dt*dz
        if i>=5000 and i%5==0: out.append(x)
    return np.array(out[:n])

def mackey(rng, n=N):
    tau=17; hist=list(rng.normal(scale=.1,size=tau)+1.2); out=[]
    for i in range(n+1000):
        xd=hist[0]; x=hist[-1]
        xn=x+0.1*(0.2*xd/(1+xd**10)-0.1*x); hist=hist[1:]+[xn]
        if i>=1000: out.append(xn)
    return np.array(out)

def gen(name, rng):
    if name=="ar1_07": return ar(rng,[0.7])
    if name=="ar2_osc": return ar(rng,[1.2,-0.6])
    if name=="ma2":
        e=rng.normal(size=N+2); return e[2:]+0.6*e[1:-1]-0.3*e[:-2]
    if name=="fgn07": return spectral_noise(rng,0.4)
    if name=="osc_noise":
        t=np.arange(N); return np.sin(2*np.pi*t/50+rng.uniform(0,6))+0.5*rng.normal(size=N)
    if name=="ar1_03": return ar(rng,[0.3])
    if name=="arma11":
        e=rng.normal(size=N+1000); x=np.zeros(N+1000)
        for t in range(1,N+1000): x[t]=0.75*x[t-1]+e[t]+0.45*e[t-1]
        return x[1000:]
    if name=="pink": return spectral_noise(rng,1.0)
    if name=="damped":
        # oscillateur lineaire force
        x=np.zeros(N+1000); v=np.zeros(N+1000); e=rng.normal(size=N+1000)
        for t in range(1,N+1000):
            v[t]=v[t-1]+0.02*(-x[t-1]-0.08*v[t-1])+0.15*e[t]; x[t]=x[t-1]+0.02*v[t]*10
        return x[1000:]
    if name=="ar1_09": return ar(rng,[0.9])
    if name=="logistic39":
        x=rng.uniform(.1,.9); out=[]
        for i in range(N+500):
            x=3.9*x*(1-x)
            if i>=500: out.append(x)
        return np.array(out)
    if name=="logistic357":
        x=rng.uniform(.1,.9); out=[]
        for i in range(N+500):
            x=3.57*x*(1-x)
            if i>=500: out.append(x)
        return np.array(out)
    if name=="henon":
        x,y=0.1,0.1; out=[]
        for i in range(N+500):
            x,y=1-1.4*x*x+y,0.3*x
            if i>=500: out.append(x)
        return np.array(out)
    if name=="lorenz": return lorenz(rng)
    if name=="tent":
        x=rng.uniform(.1,.9); out=[]
        for i in range(N+500):
            x=1.99*x if x<0.5 else 1.99*(1-x)
            if i>=500: out.append(x)
        return np.array(out)
    if name=="rossler": return rossler(rng)
    if name=="mackey": return mackey(rng)
    if name=="ikeda":
        x,y=0.1,0.0; out=[]
        for i in range(N+500):
            tt=0.4-6/(1+x*x+y*y); xn=1+0.9*(x*np.cos(tt)-y*np.sin(tt)); yn=0.9*(x*np.sin(tt)+y*np.cos(tt)); x,y=xn,yn
            if i>=500: out.append(x)
        return np.array(out)
    if name=="duffing":
        x,v=0.1,0.0; out=[]; dt=0.02
        for i in range(N*5+5000):
            a=x-x**3-0.25*v+0.3*np.cos(1.2*i*dt); v+=dt*a; x+=dt*v
            if i>=5000 and i%5==0: out.append(x)
        return np.array(out[:n] if False else out[:N])
    if name=="logistic368":
        x=rng.uniform(.1,.9); out=[]
        for i in range(N+500):
            x=3.68*x*(1-x)
            if i>=500: out.append(x)
        return np.array(out)
    if name=="garch":
        e=rng.normal(size=N+1000); x=np.zeros(N+1000); s2=np.ones(N+1000)
        for t in range(1,N+1000):
            s2[t]=0.05+0.12*x[t-1]**2+0.82*s2[t-1]; x[t]=np.sqrt(s2[t])*e[t]
        return x[1000:]
    if name=="garch2":
        e=rng.normal(size=N+1000); x=np.zeros(N+1000); s2=np.ones(N+1000)
        for t in range(1,N+1000):
            s2[t]=0.1+0.2*x[t-1]**2+0.7*s2[t-1]; x[t]=np.sqrt(s2[t])*e[t]
        return x[1000:]
    if name=="markov_ar":
        x=np.zeros(N+1000); e=rng.normal(size=N+1000); s=0
        for t in range(1,N+1000):
            if rng.random()<0.01: s=1-s
            x[t]=(0.85 if s else -0.4)*x[t-1]+e[t]
        return x[1000:]
    if name=="threshold_ar":
        x=np.zeros(N+1000); e=rng.normal(size=N+1000)
        for t in range(1,N+1000): x[t]=(0.8 if x[t-1]>0 else -0.5)*x[t-1]+0.7*e[t]
        return x[1000:]
    if name=="setar":
        x=np.zeros(N+1000); e=rng.normal(size=N+1000)
        for t in range(1,N+1000): x[t]=(0.6*x[t-1]+0.4 if x[t-1]>0.3 else -0.7*x[t-1]-0.2)+0.6*e[t]
        return x[1000:]
    if name=="sum_ar_logistic":
        a=std(ar(rng,[0.7])); l=std(gen("logistic39",rng)); return a+l
    if name=="sum_ar_henon":
        return std(ar(rng,[0.5]))+std(gen("henon",rng))
    if name=="stochvol":
        h=np.zeros(N+1000); e=rng.normal(size=N+1000); u=rng.normal(size=N+1000); x=np.zeros(N+1000)
        for t in range(1,N+1000):
            h[t]=0.95*h[t-1]+0.3*u[t]; x[t]=np.exp(h[t]/2)*e[t]
        return x[1000:]
    if name=="markov_var":
        x=np.zeros(N+1000); e=rng.normal(size=N+1000); s=0
        for t in range(1,N+1000):
            if rng.random()<0.008: s=1-s
            x[t]=0.5*x[t-1]+(2.0 if s else 0.4)*e[t]
        return x[1000:]
    if name=="regime_sine":
        t=np.arange(N); amp=np.where((t//400)%2==0,1.0,0.25)
        return amp*np.sin(2*np.pi*t/40)+0.4*rng.normal(size=N)
    raise ValueError(name)

OBS = {
 "id": lambda x: x,
 "tanh2": lambda x: np.tanh(1.5*std(x)),
 "square": lambda x: np.sign(x)*x**2/ (np.std(x)+1e-9),
 "clip": lambda x: np.clip(std(x),-1,1),
 "exp": lambda x: np.exp(0.7*std(x)),
 "abs": lambda x: np.abs(std(x)),
 "sigmoid": lambda x: 1/(1+np.exp(-2*std(x))),
 "cube": lambda x: std(x)**3,
 "sqrt_sign": lambda x: np.sign(x)*np.sqrt(np.abs(std(x))),
}
# (systeme, dynamique, observation)
KNOWN = [
 ("ar1_07","LINEAIRE","id"),("ar2_osc","LINEAIRE","id"),("ma2","LINEAIRE","id"),
 ("ar1_07","LINEAIRE","tanh2"),("ar2_osc","LINEAIRE","square"),("fgn07","LINEAIRE","exp"),
 ("logistic39","NON_LINEAIRE","id"),("henon","NON_LINEAIRE","id"),("lorenz","NON_LINEAIRE","id"),("logistic357","NON_LINEAIRE","id"),
 ("logistic39","NON_LINEAIRE","tanh2"),("henon","NON_LINEAIRE","clip"),
 ("garch","MIXTE","id"),("markov_ar","MIXTE","id"),("threshold_ar","MIXTE","id"),("sum_ar_logistic","MIXTE","id"),
 ("garch","MIXTE","tanh2"),("markov_ar","MIXTE","clip"),
]
RESERVED = [
 ("arma11","LINEAIRE","id"),("pink","LINEAIRE","id"),("damped","LINEAIRE","id"),
 ("arma11","LINEAIRE","sigmoid"),("pink","LINEAIRE","cube"),("ar1_09","LINEAIRE","sqrt_sign"),
 ("rossler","NON_LINEAIRE","id"),("mackey","NON_LINEAIRE","id"),("ikeda","NON_LINEAIRE","id"),("duffing","NON_LINEAIRE","id"),
 ("rossler","NON_LINEAIRE","tanh2"),("mackey","NON_LINEAIRE","clip"),
 ("setar","MIXTE","id"),("stochvol","MIXTE","id"),("markov_var","MIXTE","id"),("sum_ar_henon","MIXTE","id"),
 ("garch2","MIXTE","sigmoid"),("regime_sine","MIXTE","abs"),
]

def block_mean(x,k): return x[:len(x)//k*k].reshape(-1,k).mean(axis=1)

def baselines(x):
    xc=x-x.mean(); lag1=float(np.corrcoef(x[:-1],x[1:])[0,1])
    # AR5 causal R2
    X=np.column_stack([x[5-i-1:len(x)-i-1] for i in range(5)]); y=x[5:]
    X1=np.column_stack([np.ones(len(y)),X])
    coef,*_=np.linalg.lstsq(X1,y,rcond=None); pred=X1@coef
    r2=float(1-np.var(y-pred)/np.var(y))
    t=np.arange(len(x)); slope=float(np.polyfit(t,x,1)[0]*len(x)/(x.std()+1e-12))
    return {"lag1":lag1,"ar5_r2":r2,"diff_ratio":float(np.std(np.diff(x))/(np.std(x)+1e-12)),
            "trend_slope":slope,"skew":float(np.mean(((x-x.mean())/(x.std()+1e-12))**3))}

def one(task):
    split,idx,seed = task
    systems = KNOWN if split=="connu" else RESERVED
    name,dyn,obs = systems[idx]
    path=os.path.join(BASE,"records",f"{split}_{idx}_{seed}.json")
    if os.path.exists(path): return path
    m=load_mono(); rng=np.random.default_rng(seed)
    raw=gen(name,rng); x=std(OBS[obs](raw))[:N]
    scales={"micro":x,"meso":block_mean(x,4),"macro":block_mean(x,16)}
    rec={"split":split,"system":name,"dyn":dyn,"obs":"LINEAIRE" if obs=="id" else "NON_LINEAIRE",
         "obs_name":obs,"seed":seed,"n":int(len(x)),"scales":{},"baselines":baselines(x)}
    for sname,sx in scales.items():
        b=m.batterie_champs(std(sx))
        rec["scales"][sname]={"n":int(len(sx)),"fields":b,
            "c1":m.c1_confinement(std(sx)),"c4":m.c4_ralentissement(std(sx))}
    # C8 IAAFT meso 3 substituts + C7 permutation 1
    meso=std(scales["meso"]); rng2=np.random.default_rng(seed+99991)
    rec["iaaft_meso"]=[m.batterie_champs(std(m.iaaft(meso,rng2))) for _ in range(3)]
    rec["perm_meso"]=m.batterie_champs(std(rng2.permutation(meso)))
    tmp=path+".tmp"
    with open(tmp,"w") as f: json.dump(rec,f)
    os.replace(tmp,path); return path

def main():
    tasks=[]
    for i in range(len(KNOWN)):
        for s in range(4): tasks.append(("connu",i,20271201+i*100+s))
    for i in range(len(RESERVED)):
        for s in range(3): tasks.append(("reserve",i,20271301+i*100+s))
    t=time.time()
    with Pool(2) as pool:
        for j,p in enumerate(pool.imap_unordered(one,tasks),1):
            print(j,"/",len(tasks),os.path.basename(p),round(time.time()-t,1),flush=True)
    print("DONE",len(tasks),round(time.time()-t,1))

if __name__=="__main__": main()
