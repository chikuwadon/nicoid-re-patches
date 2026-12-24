"""Run actual Java menus with the instrumented API fixture; this is not an Android emulator."""
from pathlib import Path
import tempfile,subprocess,argparse
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--jdk',type=Path,help='JDK home, defaults to javac and java on PATH')
a=p.parse_args()
here=Path(__file__).resolve().parent
src=here.parents[1]/'src'
def exe(n):return str(a.jdk/'bin'/n) if a.jdk else n
with tempfile.TemporaryDirectory() as d:
 files=[*sorted((here/'fixture').rglob('*.java')),*sorted(src.glob('*.java')),here.parent/'ClockStorageGate.java',here/'MenuGate.java']
 subprocess.run([exe('javac'),'--release','8','-Xlint:-options','-encoding','UTF-8','-d',d,*map(str,files)],check=True)
 subprocess.run([exe('java'),'-XX:ActiveProcessorCount=2','-Xmx170m','-cp',d,'e.e.a.internal.survival.MenuGate'],check=True)
