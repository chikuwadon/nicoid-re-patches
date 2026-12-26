"""Finish the ordinary buildAndroid route with the private, byte-pinned cumulative candidate."""
from ci_file_hash import sha256_path
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
BASE_FILE = {"2.6.4-dev.3": "official-v263.mpp",
             "2.6.4-dev.4": "verified-2.6.4-dev.3.mpp",
             "2.6.4-dev.5": "verified-2.6.4-dev.4.mpp",
             "2.6.4-dev.6": "verified-2.6.4-dev.5.mpp",
             "2.6.4-dev.7": "verified-2.6.4-dev.6.mpp",
             "2.6.4-dev.8": "verified-2.6.4-dev.7.mpp",
             "2.6.4-dev.9": "verified-2.6.4-dev.8.mpp",
             "2.6.4-dev.10": "verified-2.6.4-dev.9.mpp",
             "2.6.4-dev.11": "verified-2.6.4-dev.10.mpp",
             "2.6.4-dev.12": "verified-2.6.4-dev.11.mpp",
             "2.6.4-dev.13": "verified-2.6.4-dev.12.mpp",
             "2.6.4-dev.14": "verified-2.6.4-dev.13.mpp",
             "2.6.4-dev.15": "verified-2.6.4-dev.14.mpp",
             "2.6.4-dev.16": "verified-2.6.4-dev.15.mpp",
             "2.6.4-dev.17": "verified-2.6.4-dev.16.mpp",
             "2.6.4-dev.18": "verified-2.6.4-dev.17.mpp",
             "2.6.4-dev.19": "verified-2.6.4-dev.18.mpp",
             "2.6.4-dev.20": "verified-2.6.4-dev.19.mpp"}


def finish(raw_output, cache, version="2.6.4-dev.3"):
    if version not in BASE_FILE:
        raise ValueError("unknown private candidate version")
    revision = ROOT / "porting" / "revisions" / ("v" + version)
    if not raw_output.is_file():
        raise ValueError("Morphe source compilation/D8 output missing")
    # Do not expose a JVM/legacy payload as the final candidate when reproduction fails.
    raw_output.unlink()
    expected = (revision / "candidate.sha256").read_text(encoding="ascii").split()[0]
    if not re.fullmatch("[a-f0-9]{64}", expected):
        raise ValueError("invalid private candidate digest")
    env = os.environ.copy()
    if env.get("JAVA_HOME_21_X64"):
        env["JAVA_HOME"] = env["JAVA_HOME_21_X64"]
        env["PATH"] = os.path.join(env["JAVA_HOME"], "bin") + os.pathsep + env["PATH"]
    java = subprocess.check_output(["java", "-XshowSettings:properties", "-version"],
                                   stderr=subprocess.STDOUT, text=True, env=env)
    if not re.search(r"(?m)^\s*java\.specification\.version\s*=\s*21\s*$", java):
        raise ValueError("private reproduction requires JDK 21; set JAVA_HOME_21_X64")
    with tempfile.TemporaryDirectory(dir=raw_output.parent) as tmp:
        candidate = Path(tmp) / "candidate.mpp"
        subprocess.run([sys.executable, str(revision / "reproduce.py"), "--cache", str(cache),
                        "--output", str(candidate)], check=True, env=env)
        if sha256_path(candidate) != expected:
            raise ValueError("private candidate differs from reviewed digest")
        subprocess.run([sys.executable, str(ROOT / ".github/scripts/verify_android_mpp.py"),
                        str(candidate), version], check=True)
        subprocess.run([sys.executable, str(revision / "qa/verify.py"),
                        str(cache / BASE_FILE[version]), str(candidate)], check=True)
        candidate.replace(raw_output)
    print(f"PASS: private build {version} SHA-256 {expected}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        raise SystemExit("Usage: finalize-private-mpp.py <compiled-mpp> <input-cache> [version]")
    finish(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), *sys.argv[3:])
