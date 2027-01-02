"""After the historical test source/patch pins pass, advance only the reviewed UI method."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from glass_fix import load,verify_final,need
def main(area,helper):
    d=load();verify_final(helper,d)
    p=area/'verify_shorts_followup.py';s=p.read_text()
    need(s.count(d['before_method'])==1 and d['after_method'] not in s,'historical glass pin anchor')
    p.write_text(s.replace(d['before_method'],d['after_method']))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
