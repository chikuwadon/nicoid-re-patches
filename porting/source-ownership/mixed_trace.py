"""Share only the newly traced concrete mixed family with historical trace batches."""
import json
from pathlib import Path
VERSION='2.7.3-dev.1'
CARD='ShortsCard274.java'
CLASSES={f'e/e/a/ShortsCard274{s}.class' for s in ('','$Grid','$BottomInk','$Thumbnail')}|{'e/e/a/ShortsPostedTime272Kt.class'}
def program(root,work):
    current=json.loads((root/'porting/current-build.json').read_text())
    if current['source_owner']!=VERSION:return None
    markers=[p/'mixed-trace.json' for p in (work,*work.parents) if (p/'mixed-trace.json').is_file()]
    if len(markers)!=1:raise ValueError('missing or ambiguous current mixed trace marker')
    marker=markers[0]
    if marker.resolve()!=marker or json.loads(marker.read_text())!={'source_owner':VERSION,'classes':sorted(CLASSES)}:
        raise ValueError('invalid current mixed trace marker')
    out=marker.parent/'mixed/program'
    if not out.is_dir() or out.resolve()!=out or {f.relative_to(out).as_posix() for f in out.rglob('*.class')}!=CLASSES:
        raise ValueError('unreviewed mixed trace class inventory')
    return out
def select(root,work,files):
    actual=program(root,work)
    if actual is None:return list(files),None
    selected=[f for f in files if f.name!=CARD]
    if len(files)-len(selected)!=1:raise ValueError('unexpected historical Java owner inventory')
    return selected,actual
