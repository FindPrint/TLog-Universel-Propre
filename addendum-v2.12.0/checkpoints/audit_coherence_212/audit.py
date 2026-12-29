import subprocess,sys,json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parent.parent.parent; MONO=ROOT/"monolith/TLog_Universel_Propre.py"
src=MONO.read_text()
def run(args):
    p=subprocess.run([sys.executable,str(MONO)]+args,capture_output=True,text=True,timeout=180)
    try: d=json.loads(p.stdout)
    except: d={"stdout":p.stdout[:200]}
    return p.returncode,d
cap=json.loads(subprocess.check_output([sys.executable,str(MONO),"--capabilities"]))
checks={}
checks["routes_24_contrats_24"]=len(cap["routes_canoniques"])==24 and set(cap["routes_canoniques"])==set(cap["contrats_routes"])
checks["classes_C1_C8"]=cap["classes"]=={'C1':'confinement','C2':'saturation-rugosite','C3':'criticite-transition','C4':'criticite-ralentissement','C5':'dynamique-complexite','C6':'chaos','C7':'nulls simples','C8':'IAAFT seul'}
checks["verdict_null_prediction"]=cap["verdict_regime"] is None and cap["prediction"]=="NON_DEMONTREE"
checks["aucun_domaine_code"]=all(not re.search(p,src) for p in [r'\bPDAC\b',r'\bEEG\b',r'\bCHB\b',r'\bSiena\b',r'\bHAR\b'])
checks["d_ref_4_seulement_refus"]=src.count("d_ref = 4")==2 and "refusé sans hypothèse nommée" in src
for r in ["--private-next","--rot","--f3","--inconnu"]:
    rc,d=run([r]); checks[f"refus_{r}"]=rc==2 and d.get("statut")=="REFUS"
for r in ["--evaluation-gardee","--direction-rang","--calibration-d","--multi-references","--hybride","--tlog-conditions","--evaluate-gates","--survie"]:
    rc,d=run([r]); checks[f"optin_sans_input_{r}"]=rc==2 and d.get("verdict_regime") is None
rc,ver=run(["--verify"]); checks["verify_rc0"]=rc==0
out={"checks":checks,"tous":all(checks.values()),"version":cap["version"],"sha":cap["monolithe_sha256"],"routes":cap["routes_canoniques"]}
pathlib.Path(__file__).with_name("resultats.json").write_text(json.dumps(out,indent=1,ensure_ascii=False))
print(json.dumps(out,indent=1,ensure_ascii=False))
