import hashlib, importlib.util, json, pathlib
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("cand",HERE/"candidat_2.12.0.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
records=[]
for rep in range(20):
    rng=np.random.default_rng(2026123600+rep); n=400; bord=rng.random(n)
    mat=np.column_stack([bord,np.where(bord>0.97,4.0,0.0)+rng.normal(0,.2,n),
        rng.normal(0,1,n),rng.normal(0,1,n),rng.normal(0,1,n)])
    out=m.rotation(["bord","f_bord","bruit1","bruit2","bruit3"],mat,"bord",seed=rep,n_null=0,n_boot=10,politique_primaire="abstention")
    sa=out["selection_primaire"]
    ss=m.selection_primaire_rotation(out["rotations_familles"]["par_controle"],"suivant")
    cl=sa["classement_maxsep"]; elig={r["controle"]:r["eligible_primaire"] for r in cl}
    suivant=next((r["controle"] for r in cl if r["eligible_primaire"]),None)
    records.append({"rep":rep,"premier":cl[0]["controle"],"premier_bord":not cl[0]["eligible_primaire"],
      "primaire_abstention":sa["primaire"],"statut_abstention":sa["statut"],
      "primaire_suivant":ss["primaire"],
      "primaire_jamais_bord":all(p is None or elig[p] for p in (sa["primaire"],ss["primaire"])),
      "suivant_correct":ss["primaire"]==suivant,"classement":cl})
    print(rep,cl[0]["controle"],sa["statut"],ss["primaire"],flush=True)
pb=[r for r in records if r["premier_bord"]]
portes={"primaire_jamais_bord_20sur20":bool(all(r["primaire_jamais_bord"] for r in records)),
 "abstention_si_premier_bord_100pct":bool(all(r["primaire_abstention"] is None for r in pb)),
 "suivant_correct_20sur20":bool(all(r["suivant_correct"] for r in records)),
 "premier_bord_au_moins_10sur20":bool(len(pb)>=10)}
out={"protocole_v2_sha256":hashlib.sha256((HERE/"PROTOCOLE_GELE_V2_BANC_A.md").read_bytes()).hexdigest(),
 "premier_bord":"%d/20"%len(pb),"portes":portes,"toutes_tenues":bool(all(portes.values())),"records":records}
(HERE/"resultats_v2.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({"premier_bord":out["premier_bord"],"portes":portes},indent=2))
