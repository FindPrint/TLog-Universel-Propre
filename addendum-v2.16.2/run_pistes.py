#!/usr/bin/env python3
"""Pistes A/B + solutions propres, harnais externe, protocole gelé 0ce0857b."""
import importlib.util, json, math
import numpy as np

spec = importlib.util.spec_from_file_location(
    "mono2161", "/home/hatch/workspace/user/files/Monolithe_2.16.1_Theoreme_TLog_1_7o04.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
rng = np.random.default_rng(20261230)
out = {}

def eval_B(cal, D_b, b_b, u_b, D_perm=None):
    yt, yp = [], []
    Ds = sorted(set(D_b.tolist()))
    perm = dict(zip(Ds, D_perm)) if D_perm is not None else {d: d for d in Ds}
    for d in Ds:
        sel = D_b == d; o = np.argsort(b_b[sel]); bs, us = b_b[sel][o], u_b[sel][o]
        if len(bs) < 2: continue
        pred = M.flot_bernoulli_exact(bs[1:], perm[d], R=cal["R_appris_A"],
            s=cal["s_appris_A"], a=cal["a_appris_A"], u0=float(us[0]), b0=float(bs[0]))
        yt.extend(np.log(us[1:])); yp.extend(np.log(np.maximum(pred, 1e-300)))
    yt, yp = np.array(yt), np.array(yp)
    return float(np.mean(np.abs(yt - yp))), yt, yp

def pisteA(name, mat):
    D, b, u, bloc = mat.T
    mA, mB = bloc == 0, bloc == 1
    cal = M._calibrer_flot_bernoulli_A(D[mA], b[mA], u[mA])
    mae, yt, yp = eval_B(cal, D[mB], b[mB], u[mB])
    # bootstrap grappes: trajectoires D de A rééchantillonnées
    Ds = sorted(set(D[mA].tolist())); boots = []
    for _ in range(100):
        pick = rng.choice(Ds, size=len(Ds), replace=True)
        if len(set(pick.tolist())) < 3: continue
        rows = np.vstack([mat[mA][D[mA] == d] for d in pick])
        try:
            c = M._calibrer_flot_bernoulli_A(rows[:,0], rows[:,1], rows[:,2])
            boots.append([c["R_appris_A"], c["s_appris_A"], c["a_appris_A"]])
        except Exception: pass
    boots = np.array(boots)
    ic = {k: [float(np.percentile(boots[:,i],2.5)), float(np.percentile(boots[:,i],97.5))]
          for i,k in enumerate(["R","s","a"])} if len(boots) else None
    # permutation D sur B
    DsB = sorted(set(D[mB].tolist())); maes_perm = []
    for _ in range(200):
        p = rng.permutation(DsB)
        if list(p) == DsB: continue
        maes_perm.append(eval_B(cal, D[mB], b[mB], u[mB], D_perm=p)[0])
    pval = float((1 + sum(x <= mae for x in maes_perm)) / (1 + len(maes_perm)))
    return {"calibration": {k: cal[k] for k in ["R_appris_A","s_appris_A","a_appris_A","rmse_ln_u_A"]},
            "mae_B": mae, "bootstrap_n": int(len(boots)), "IC95": ic,
            "IC95_R_largeur": float(ic["R"][1]-ic["R"][0]) if ic else None,
            "permutation_D_p": pval, "mae_perm_mediane": float(np.median(maes_perm))}

for name in ["flot", "leurre"]:
    mat = np.loadtxt(f"sorties/{name}.csv", delimiter=",", skiprows=1)
    out[f"pisteA_{name}"] = pisteA(name, mat)
    print(name, json.dumps(out[f"pisteA_{name}"], indent=1))

# Piste B: Ising D=2,3,4 à Tc, u(b)=Var(moyenne de bloc), b taille linéaire
def ising(D, L, T, seed, sweeps=3000):
    return ising_vec(D,L,T,seed,sweeps)
def ising_vec(D,L,T,seed,sweeps):
    r=np.random.default_rng(seed); s=r.choice([-1.,1.],size=(L,)*D)
    grids=np.indices((L,)*D); parity=(grids.sum(axis=0)%2==0)
    for sweep in range(sweeps):
        for par in (True,False):
            nb=np.zeros_like(s)
            for ax in range(D): nb+=np.roll(s,1,ax)+np.roll(s,-1,ax)
            dE=2*s*nb; acc=(dE<=0)|(r.random(s.shape)<np.exp(-np.maximum(dE,0)/T))
            flip=acc&(parity==par); s=np.where(flip,-s,s)
    return s
def ising_old(D, L, T, seed, sweeps=3000):
    r = np.random.default_rng(seed)
    s = r.choice([-1,1], size=(L,)*D).astype(np.int8)
    # Metropolis balayages vectorisés par sous-réseau biparti approx: sites aléatoires
    N = L**D
    for sweep in range(sweeps):
        for _ in range(N):
            idx = tuple(r.integers(0, L, D))
            nb = 0
            for ax in range(D):
                for sh in (-1,1):
                    j = list(idx); j[ax] = (j[ax]+sh) % L; nb += s[tuple(j)]
            dE = 2*s[idx]*nb
            if dE <= 0 or r.random() < math.exp(-dE/T): s[idx] *= -1
    return s.astype(float)

rows = []
cfg = [(2, 32, 2.269185), (3, 16, 4.5115), (4, 8, 6.680)]
for D, L, Tc in cfg:
    for bloc, seeds in [(0, range(101,107)), (1, range(201,207))]:
        # u par (D,bloc): moyenne sur graines de Var bloc, trajectoire unique par D/bloc
        acc = {}
        for seed in seeds:
            s = ising(D, L, Tc, seed, sweeps=800 if D<4 else 500)
            for bb in [1,2,4]:
                if bb > L//2: continue
                sh = []
                for ax in range(D): sh += [L//bb, bb]
                blocks = s.reshape(sh)
                axes = tuple(range(1, 2*D, 2))
                bm = blocks.mean(axis=axes)
                acc.setdefault(bb, []).append(float(np.var(bm)))
        for bb, vals in sorted(acc.items()):
            rows.append([D, bb, float(np.mean(vals)), bloc])
            print("ising", D, bb, bloc, np.mean(vals))
matI = np.array(rows, float)
np.savetxt("sorties/ising_flot.csv", matI, delimiter=",", header="D,b,u,bloc", comments="")
resI = M.theoreme_flot_local(header=["D","b","u","bloc"], mat=matI)
out["pisteB_ising"] = {"lignes": rows, "statut": resI["statut"],
    "validation": resI["validation_empirique_hors_echantillon"]}
try: out["pisteA_ising"] = pisteA("ising", matI)
except Exception as e: out["pisteA_ising"] = {"erreur": str(e)}
print("ising", json.dumps(out["pisteB_ising"], indent=1, default=str))
print("isingA", json.dumps(out["pisteA_ising"], indent=1, default=str))

# Solutions propres: prédiction synthétique graines neuves, baseline vs +tension/abstention
def feats(x):
    lag1 = np.corrcoef(x[:-1], x[1:])[0,1]
    d = np.diff(x)
    prof = np.array([np.std(x[len(x)//2:])/max(np.std(x[:len(x)//2]),1e-9),
                     np.mean(np.abs(d))/max(np.std(x),1e-9), lag1,
                     np.std(d)/max(np.std(x),1e-9),
                     np.mean(x>np.median(x)), float(np.mean(np.diff(np.sign(d))!=0))])
    diff = prof - np.median(prof)
    rho = 1 - abs(np.mean(diff))/max(np.sqrt(np.mean(diff**2)),1e-12)
    opp = float(np.sum(diff>0)*np.sum(diff<0))/9.0
    return np.array([lag1, np.std(x)]), np.array([lag1, np.std(x), rho, opp])

def gen(kind, r, n=400):
    if kind==0:  # AR persistant
        e=r.normal(size=n); x=np.zeros(n)
        for i in range(1,n): x[i]=0.9*x[i-1]+e[i]
        return x
    if kind==1:  # logistique chaos
        x=np.empty(n+200); x[0]=r.uniform(.1,.9)
        for i in range(1,len(x)): x[i]=4*x[i-1]*(1-x[i-1])
        return (x[200:]-.5)*2
    return np.sin(2*np.pi*np.arange(n)/r.uniform(20,80))+0.3*r.normal(size=n)

def auc(y, s):
    pos, neg = s[y==1], s[y==0]
    return float(np.mean([np.mean(p>neg)+0.5*np.mean(p==neg) for p in pos]))

def run_pred(seed0, nper=120):
    r=np.random.default_rng(seed0); Xb,Xt,y=[],[],[]
    for kind in range(3):
        for _ in range(nper):
            fb,ft=feats(gen(kind,r)); Xb.append(fb); Xt.append(ft); y.append(1 if kind==1 else 0)
    return np.array(Xb),np.array(Xt),np.array(y)

Xb,Xt,y = run_pred(777); Xb2,Xt2,y2 = run_pred(888)
def logit_fit(X,y):
    X1=np.column_stack([np.ones(len(X)),X]); w=np.zeros(X1.shape[1])
    for _ in range(500):
        p=1/(1+np.exp(-X1@w)); g=X1.T@(p-y)/len(y)+1e-3*w; w-=0.5*g
    return w
def logit_pred(X,w): return 1/(1+np.exp(-np.column_stack([np.ones(len(X)),X])@w))
mu_b,sd_b=Xb.mean(0),Xb.std(0)+1e-9; mu_t,sd_t=Xt.mean(0),Xt.std(0)+1e-9
wb=logit_fit((Xb-mu_b)/sd_b,y); wt=logit_fit((Xt-mu_t)/sd_t,y)
pb=logit_pred((Xb2-mu_b)/sd_b,wb); pt=logit_pred((Xt2-mu_t)/sd_t,wt)
ab,at=auc(y2,pb),auc(y2,pt)
# abstention: garder 70% marges les plus grandes (seuil calibration)
pc=logit_pred((Xt-mu_t)/sd_t,wt); thr=np.quantile(np.abs(pc-.5),0.3)
keep=np.abs(pt-.5)>=thr
acc_full=float(np.mean((pt>.5)==y2)); acc_keep=float(np.mean((pt[keep]>.5)==y2[keep]))
out["solutions_prediction"]={"tache":"chaos logistique vs AR/sinus, graines neuves 888",
 "AUC_baseline_lag1_std":ab,"AUC_plus_tension":at,"gain":at-ab,
 "porte_gain_003":bool(at-ab>=0.03),
 "abstention_couverture":float(keep.mean()),"exactitude_pleine":acc_full,
 "exactitude_gardee70":acc_keep}
print(json.dumps(out["solutions_prediction"],indent=1))
json.dump(out, open("resultats_pistes.json","w"), indent=1, default=str)
print("DONE")
