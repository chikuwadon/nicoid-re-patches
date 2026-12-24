"""Trace production Java and exercise private model fixtures. No app bytecode or signing material required."""
from pathlib import Path as P
import argparse,subprocess,tempfile
HERE=P(__file__).resolve().parent
PKG='e.e.a.internal.survival.'
def run(argv,log=False):
 p=subprocess.run([str(q) for q in argv],stdout=subprocess.PIPE if log else None,stderr=subprocess.STDOUT if log else None)
 if p.returncode:
  if log:print(p.stdout.decode(errors='replace')[-2500:])
  p.check_returncode()
 if log:return p.stdout.decode(errors='replace')
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sdk',type=P,required=True)
 p.add_argument('--javac',default='javac');p.add_argument('--java',default='java');p.add_argument('--logs',type=P)
 a=p.parse_args();tc=HERE/'tests'
 with tempfile.TemporaryDirectory() as temp:
  w=P(temp);main=w/'main';main.mkdir();st=w/'test';st.mkdir()
  def compile(out,cp,files):
   run([a.javac,'--release','8','-encoding','UTF-8','-Xlint:-options','-proc:none','-classpath',cp,'-d',out,*files])
  compile(main,a.sdk,[*sorted((HERE/'compile-only').glob('*.java')),*sorted((HERE/'src').glob('*.java'))])
  gates=[*sorted(p for p in tc.glob('*Gate.java') if p.stem!='ClockStorageGate' and p.stem!='UiGate')]
  compile(st,str(main)+':'+str(a.sdk),gates)
  fakes=sorted((tc/'stubs').rglob('*.java'))
  compile(st,str(main),[*fakes,tc/'ClockStorageGate.java'])
  names=[p.stem for p in gates]+['ClockStorageGate']
  for name in names:
   args=[str(tc/'spec-oracle.tsv')]if name=='SpecGate'else[]
   output=run([a.java,'-Xmx240m','-cp',str(st)+':'+str(main)+':'+str(a.sdk),PKG+name,*args],True)
   if a.logs:
    a.logs.mkdir(parents=True,exist_ok=True);(a.logs/(name+'.log')).write_text(output)
 print('PASS private candidate host qualification:',len(names),'suites')
if __name__=='__main__':main()
