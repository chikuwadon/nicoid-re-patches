import sys,subprocess
from pathlib import Path
if __name__=="__main__":subprocess.run([sys.executable,"-B",Path(__file__).resolve().parents[2]/"revisions/v2.7.3-dev.107/compose.py",*sys.argv[1:]],check=True)
