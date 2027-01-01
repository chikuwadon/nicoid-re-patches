"""Pin the emitted Kotlin definition and Java bridge in the actual candidate."""
import json,re,sys,hashlib
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from reproduce import CARD,NEW,DELEGATE,PROGRAM,prior
_,candidate,_,helper,*_=map(Path,sys.argv[1:])
plan=json.loads((HERE/'ownership.json').read_text())
def need(ok,msg):
    if not ok:raise ValueError(msg)
for owner in PROGRAM:
    p=helper/(owner[1:-1]+'.smali')
    need(hashlib.sha256(p.read_bytes()).hexdigest()==plan['program'][owner]['after'],'mixed owner mismatch '+owner)
card=(helper/(CARD[1:-1]+'.smali')).read_text()
kt=(helper/(NEW[1:-1]+'.smali')).read_text()
need(card.count(DELEGATE)==1,'missing/duplicate bridge')
need(set(re.findall(r'Lkotlin/[^;\s]+;',kt))=={'Lkotlin/Metadata;'} and 'Lkotlinx/' not in kt and 'Lorg/jetbrains/' not in kt,'runtime dependency drift')
with ZipFile(candidate) as z:
    types=list(prior.bundle_definitions(z))
    need(types.count(NEW)==1 and types.count('Lkotlin/Metadata;')==1,'unresolved/duplicated Kotlin owner/metadata')
print('PASS exact emitted mixed owners and existing Kotlin Metadata only; no runtime stub/stdlib additions')
