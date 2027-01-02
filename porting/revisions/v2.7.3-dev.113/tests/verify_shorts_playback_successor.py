"""Advance only the approved native fragment pin; retain all previous Shorts gates."""
from pathlib import Path
import hashlib,json,sys,tempfile,runpy
HERE=Path(__file__).resolve().parents[1];REV=HERE.parent
old=REV/'v2.7.1-dev.6/tests/verify_shorts_playback.py'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='2ea9dc50493199a178ed255be56e85475760af7c6b0d3e17968af0bdb0202757'
prior=json.loads((REV/'v2.7.1-dev.7/candidate.json').read_text())['owners']['helper']
lock=json.loads((REV/'v2.7.3-dev.102/integration-ownership.json').read_text())
text=old.read_text()
for owner,digest in {'PlayerIcons':'5ff41a0c49524bf6a2de08491e0d0da8547529a7f7300a06190f180f3705d737',
                     'VideoDetails$LikeIcon':'2b24f65dc37a95bd38dfd2b9a2828d0538cd2f5d200351a4f487cf526659762f',
                     'VideoDetails$FollowIcon':'29647afb28565eca152a622211ca8aef4aee37a9549a47bffbe1ea2b88f55828'}.items():
    row=prior['Le/e/a/'+owner+';'];assert row['before']==digest and text.count(digest)==1
    text=text.replace(digest,row['after'])
row=lock['owners']['native']['Lcom/sauzask/nicoid/NicoidVideoFragment;']
assert row['before']=='dca36a11c7925da3f0120b2e69d4c63c1004c6f4d8952794cbfecb7f32dfb149' and text.count(row['before'])==1
successor=json.loads((HERE/'candidate.json').read_text())['scopes']['native']['Lcom/sauzask/nicoid/NicoidVideoFragment;']
assert successor['before']==row['after']
text=text.replace(row['before'],successor['after'])
text=text.replace('unchanged 28 reference owners, 10 normal methods','24 unchanged reference owners, four individually advanced owner pins, and 10 unchanged normal methods')
with tempfile.TemporaryDirectory() as t:
    f=Path(t)/'accepted-playback.py';f.write_text(text)
    runpy.run_path(str(f),run_name='__main__')
