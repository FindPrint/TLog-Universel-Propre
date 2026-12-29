#!/usr/bin/env python3
"""Analyse du lot Lorenz plafond selon le protocole gelé. Lit les
checkpoints individuels, écrit resultats.json. Aucun recalcul."""
import collections, json, statistics
from pathlib import Path
BASE = Path(__file__).parent
rows = [json.loads(p.read_text()) for p in sorted((BASE / "checkpoints").glob("*.json"))]
lor = [d for d in rows if d["kind"] == "series" and d["system"] == "lorenz"]
nulls = [d for d in rows if d["kind"] == "series" and d["system"] != "lorenz"]
iaaft = [d for d in rows if d["kind"] == "iaaft_lorenz"]
succes = sum(bool(d["analysis"].get("succes_seed")) for d in lor)
k = sum(d["analysis"]["verdict"] in ("saturation", "criticite", "divergence") for d in nulls)
res = {
    "protocole": "PROTOCOLE_GELE_LORENZ_PLAFOND.md",
    "cellules": len(rows),
    "lorenz": {
        "n_graines": len(lor),
        "plateau_ponctuel": sum(d["analysis"]["plateau"]["m0"] is not None for d in lor),
        "succes": succes, "porte_succes": 16,
        "detail": [{"seed": d["seed"], "verdict": d["analysis"]["verdict"],
                    "plateau": d["analysis"]["plateau"],
                    "freq_bootstrap": d["analysis"].get("bootstrap", {}).get("freq_plateau"),
                    "succes_seed": bool(d["analysis"].get("succes_seed"))} for d in lor],
        "d2_median_par_m": {str(m): statistics.median(
            next(r["D2"] for r in d["analysis"]["d2_curve"] if r["m"] == m) for d in lor)
            for m in range(2, 15)},
    },
    "nuls": {"n_cellules": len(nulls), "k_faux_regimes": k,
             "par_systeme": {s: dict(collections.Counter(
                 d["analysis"]["verdict"] for d in nulls if d["system"] == s))
                 for s in ("bruit_blanc", "ar1_phi05", "ar1_phi09")}},
    "iaaft": {"n_trajectoires": len(iaaft),
              "regimes": dict(collections.Counter(
                  r for d in iaaft for r in d["families"]["iaaft"]))},
    "verdict": "TENU" if (succes >= 16 and k == 0) else "NON_TENU",
    "integration": "aucune",
}
(BASE / "resultats.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps({kk: res[kk] for kk in ("cellules", "verdict", "integration")}))
print("lorenz plateau", res["lorenz"]["plateau_ponctuel"], "succes", succes,
      "k", k, "/", len(nulls), "iaaft", res["iaaft"]["regimes"])
