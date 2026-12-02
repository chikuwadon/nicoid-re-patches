#!/usr/bin/env python3
"""Verify exact stable MPP baseline and emitted ambient-only DEX changes."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

BASE_SHA = "003c3694a9862c60bf214d91fdd952691185f8f90abf8f8b29f7fc8bc137cad8"
HELPERS = "nicoid/helpers.mpe"
MANIFEST = "META-INF/MANIFEST.MF"
AMBIENT = "e/e/a/AmbientLight$Layer.smali"
VERSION = {"e/e/a/ModernShorts.smali", "e/e/a/PatchVersion237.smali"}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def compare(stable, candidate, tools, report):
    require(sha(stable) == BASE_SHA, "Wrong published v2.3.1 baseline")
    cp = ":".join(str(p) for p in sorted(tools.rglob("*.jar")))
    require(cp, "Missing smali tools")
    with ZipFile(stable) as a, ZipFile(candidate) as b:
        names = set(a.namelist())
        require(len(a.namelist()) == len(b.namelist()) == len(names) == 87 and names == set(b.namelist()), "MPP inventory differs")
        require(a.testzip() is None and b.testzip() is None, "Invalid MPP")
        require(b.read(MANIFEST) == a.read(MANIFEST).replace(b"Version: 2.3.1\r\n", b"Version: 2.3.2-dev.1\r\n"), "Manifest differs beyond version")
        for name in sorted(names - {HELPERS, MANIFEST}):
            require(a.read(name) == b.read(name), "Non-ambient MPP member changed: " + name)
        with tempfile.TemporaryDirectory() as tmp:
            w = Path(tmp)
            classes = []
            for label, archive in (("old", a), ("new", b)):
                dex = w / (label+".dex")
                dex.write_bytes(archive.read(HELPERS))
                folder = w/label
                subprocess.run(["java", "-Xmx850m", "-cp", cp, "org.jf.baksmali.Main", "disassemble", "-a", "28", "-o", str(folder), str(dex)], check=True)
                classes.append({p.relative_to(folder).as_posix(): p for p in folder.rglob("*.smali")})
            old, new = classes
            require(old.keys() == new.keys() and len(old) == 8908, "Helper inventory changed")
            changed = {n for n in old if old[n].read_bytes() != new[n].read_bytes()}
            require(changed == VERSION | {AMBIENT}, "Unexpected helper changes: "+str(sorted(changed)))
            for n in VERSION:
                require(new[n].read_bytes() == old[n].read_bytes().replace(b"2.3.1", b"2.3.2-dev.1"), "Non-version helper change: "+n)
            text = new[AMBIENT].read_text()
            require(text.count("->ambient232Read(") == 1 and text.count("->ambient232Schedule(") == 1, "Missing emitted call sites")
            require(text.count("->getBitmap(Landroid/graphics/Bitmap;)Landroid/graphics/Bitmap;") == 1, "Unexpected capture inventory")
    result = {"baseline_sha256": BASE_SHA, "candidate_sha256": sha(candidate), "candidate_size": candidate.stat().st_size,
              "identical_mpp_members": 85, "helper_classes": 8908, "changed_classes": sorted(changed),
              "device_verified": False}
    report.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print("PASS: exact v2.3.1 baseline; only ambient Layer and two version helpers changed")
if __name__ == "__main__":
    require(len(sys.argv) == 5, "Usage: verify_candidate.py stable.mpp candidate.mpp smali-tools report.json")
    compare(*map(Path,sys.argv[1:]))
