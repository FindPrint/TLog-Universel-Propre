#!/usr/bin/env python3
"""Vérificateur une commande / one-command checker. Échec bruyant.
Vérifie présence, liens relatifs des README, licences/citation, SHA monolithe
courant si présent, manifeste addendum si présent. Ne prouve aucune science.
Usage: python3 tools/verifier_depot.py [--selftest]
"""
import hashlib, pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
MONO = ROOT/"addendum-v2.12.0/monolith/TLog_Universel_Propre.py"
MONO_SHA = "fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd"
REQUIRED = ["README.md","README.en.md","LICENSE","CITATION.cff","PROVENANCE.md",
 "CONTRIBUTING.md","CODE_OF_CONDUCT.md","SECURITY.md","docs/REPRODUCTION.md",
 "docs/GLOSSAIRE.md","docs/PARCOURS.md","docs/DEMONSTRE_NON_OUVERT.md",
 "docs/GUIDE_FICHIERS.md","docs/ERRATA_DECISIONS.md","docs/ACCESSIBILITE.md",
 "examples/README.md"]
def fail(msg): print("ECHEC:",msg); return 1
def main():
    rc=0
    for rel in REQUIRED:
        if not (ROOT/rel).is_file(): rc=fail(f"manquant {rel}")
    lic=(ROOT/"LICENSE").read_text(encoding="utf-8",errors="replace") if (ROOT/"LICENSE").exists() else ""
    if "MIT License" not in lic: rc=fail("LICENSE MIT introuvable")
    cit=(ROOT/"CITATION.cff").read_text(encoding="utf-8",errors="replace") if (ROOT/"CITATION.cff").exists() else ""
    if "0009-0001-0166-6264" not in cit: rc=fail("ORCID absent CITATION.cff")
    for readme in ["README.md","README.en.md"]:
        p=ROOT/readme
        if not p.exists(): continue
        for m in re.finditer(r"\]\(([^)#]+)(?:#[^)]*)?\)",p.read_text(encoding="utf-8")):
            u=m.group(1)
            if u.startswith(("http://","https://","mailto:")): continue
            if not (ROOT/u).exists(): rc=fail(f"lien cassé {readme} -> {u}")
    if MONO.is_file():
        h=hashlib.sha256(MONO.read_bytes()).hexdigest()
        if h!=MONO_SHA: rc=fail(f"SHA monolithe {h} != {MONO_SHA}")
        else: print("OK SHA monolithe 2.12.0")
    else:
        print("NOTE monolithe addendum-v2.12.0 absent de cette copie (vérification partielle)")
    man=ROOT/"addendum-v2.12.0/MANIFEST_SHA256.txt"
    if man.is_file():
        bad=0
        for line in man.read_text(encoding="utf-8").splitlines():
            if not line.strip(): continue
            sha,rel=line.split(None,1); rel=rel.strip().lstrip("*")
            f=ROOT/"addendum-v2.12.0"/rel
            if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=sha: bad+=1; print("ECHEC manifeste",rel)
        if bad: rc=1
        else: print("OK manifeste addendum-v2.12.0 écart 0")
    if "--selftest" in sys.argv and MONO.is_file():
        r=subprocess.run([sys.executable,str(MONO),"--verify"],capture_output=True,text=True)
        print("verify rc",r.returncode)
        if r.returncode!=0: rc=fail("monolithe --verify")
    print("RESULTAT:", "OK" if rc==0 else "ECHEC BRUYANT — voir ci-dessus")
    return rc
if __name__=="__main__": raise SystemExit(main())
