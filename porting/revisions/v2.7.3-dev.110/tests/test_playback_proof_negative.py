"""Targeted fail-closed changes against actual generated source proof trees."""
import shutil,sys,tempfile
from pathlib import Path
from verify_playback_data import verify_data
from verify_playback_ui import verify_icons,verify_insets
data,icons,insets,approved=map(Path,sys.argv[1:5])
cases=[
 (data,verify_data,'QueueSession265$State.smali','-0x1','-0x2'),
 (data,verify_data,'QueueSession265$Flight.smali','->playEpoch()J','->orderVersion()J'),
 (data,verify_data,'VideoTabInlineController248$Request.smali','->create(Ljava/lang/String;Ljava/lang/String;I)','->wrongCreate(Ljava/lang/String;Ljava/lang/String;I)'),
 (data,verify_data,'PopupReturn244$Pending.smali','getPlaybackSpeed','getDuration'),
 (data,verify_data,'PlaybackPresentation.smali','div-float/2addr','mul-float/2addr'),
 (icons,verify_icons,'PlayerIcons$3.smali','lambda$2','lambda$1'),
 (insets,verify_insets,'NormalVideoInsets$Alignment.smali','0x1e','0x1f'),
 (insets,verify_insets,'NormalVideoInsets$Alignment.smali','->getRootWindowInsets()','->getOtherWindowInsets()'),
]
for root,fn,name,old,new in cases:
    with tempfile.TemporaryDirectory() as td:
        out=Path(td)/'proof';shutil.copytree(root,out);p=out/name;s=p.read_text();assert old in s,(name,old)
        p.write_text(s.replace(old,new,1))
        try:fn(out,approved)
        except (ValueError,AssertionError,KeyError):pass
        else:raise AssertionError('accepted mutation '+name+' '+old)
print('PASS 8 strict playback data/queue/inset/callback proof negatives',flush=True)
