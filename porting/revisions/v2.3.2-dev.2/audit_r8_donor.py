#!/usr/bin/env python3
"""Compare donor D8/R8 APKs and identify duplicate resolved classfiles.
This is deliberately NOT an installer or an optimized application APK.
"""
import collections
import hashlib
import importlib.util
import io
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

p=Path(__file__).resolve().parents[1]/"v2.3.0-release/tools/cast_optimize232.py"
spec=importlib.util.spec_from_file_location("cast_optimize",p)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
require=mod.require

def runtime(root):
    artifacts={}
    owners=collections.defaultdict(list)
    for line in (root/"coordinates.tsv").read_text().splitlines():
        coordinate,name=line.split("\t")
        data=(root/name).read_bytes()
        require(coordinate not in artifacts,"Duplicate resolved coordinate: "+coordinate)
        artifacts[coordinate]={"file":name,"sha256":mod.sha(data),"bytes":len(data)}
        jars=[]
        if name.endswith(".aar"):
            with ZipFile(io.BytesIO(data)) as z:
                jars=[(n,z.read(n)) for n in z.namelist() if n=="classes.jar" or (n.startswith("libs/") and n.endswith(".jar"))]
        elif name.endswith(".jar"):
            jars=[(name,data)]
        for jar,raw in jars:
            with ZipFile(io.BytesIO(raw)) as z:
                for n in z.namelist():
                    if n.endswith(".class") and not n.startswith("META-INF/"):
                        owners[n].append({"coordinate":coordinate,"jar":jar,"sha256":mod.sha(z.read(n))})
    return artifacts,{n:rows for n,rows in sorted(owners.items()) if len(rows)>1}

def apk(path):
    result={"classes":set(),"dex_bytes":0,"methods":0,"fields":0}
    with ZipFile(path) as z:
        require(z.testzip() is None,"Invalid donor APK")
        for n in z.namelist():
            if not re.fullmatch(r"classes(?:[0-9]+)?\.dex",n):
                continue
            x=mod.dex_inventory(z.read(n))
            require(not result["classes"] & x["names"],"Duplicate donor class")
            result["classes"].update(x["names"])
            result["dex_bytes"]+=x["bytes"];result["methods"]+=x["methods"];result["fields"]+=x["fields"]
    require(result["classes"],"Empty donor DEX inventory")
    return result

def audit(before,after,runtime_before,runtime_after,mapping,out):
    a,dups=runtime(runtime_before);b,dups2=runtime(runtime_after)
    require(a==b and dups==dups2,"R8 and D8 dependency resolution differs")
    lock=json.loads((p.parents[1]/"provenance/sdk-lock-dev24.json").read_text())
    for row in lock:
        key="com.google.android.gms:"+row["module"]+":"+row["version"]
        require(key in a and a[key]["sha256"]==row["downloads"]["aar"]["sha256"],"Official SDK lock mismatch: "+key)
    x,y=apk(before),apk(after)
    protected={n for n in x["classes"] if n.startswith(("Lcom/google/android/gms/","Lapp/nicoid/castmigration/"))}
    require(protected<=y["classes"],"R8 removed protected GMS/bridge type: "+str(sorted(protected-y["classes"])))
    removed=x["classes"]-y["classes"]
    added=y["classes"]-x["classes"]
    compiler=[line for line in mapping.read_text().splitlines()[:20] if line.startswith("# compiler")]
    result={"scope":"Standalone official CAF donor only; not applied to nicoid MPP",
            "compiler":compiler,"baseline_apk_bytes":before.stat().st_size,"optimized_apk_bytes":after.stat().st_size,
            "before_classes":len(x["classes"]),"after_classes":len(y["classes"]),
            "before_dex_bytes":x["dex_bytes"],"after_dex_bytes":y["dex_bytes"],
            "before_method_ids":x["methods"],"after_method_ids":y["methods"],
            "before_field_ids":x["fields"],"after_field_ids":y["fields"],
            "removed_classes":sorted(removed),"added_classes":sorted(added),"protected_classes":len(protected),
            "runtime_artifacts":a,"duplicate_classfiles":dups,
            "identical_duplicate_classfiles":sum(len({v["sha256"] for v in rows})==1 for rows in dups.values()),
            "conflicting_duplicate_classfiles":sum(len({v["sha256"] for v in rows})!=1 for rows in dups.values()),
            "runtime_verified":False}
    out.write_text(json.dumps(result,indent=2)+"\n")
    print("R8 donor audit:",json.dumps({k:v for k,v in result.items() if k not in {"removed_classes","added_classes","runtime_artifacts","duplicate_classfiles"}}))
if __name__=="__main__":
    require(len(sys.argv)==7,"Usage: audit_r8_donor.py before.apk after.apk before-runtime after-runtime mapping.txt report.json")
    audit(*map(Path,sys.argv[1:]))
