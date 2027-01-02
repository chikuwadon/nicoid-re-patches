from pathlib import Path
from zipfile import ZipFile
import subprocess,sys,tempfile,os
H=Path(__file__).resolve().parent
mpp,projector,cache=map(Path,sys.argv[1:]);sys.path.insert(0,str(projector))
from enjarify.parsedex import DexFile
from enjarify.jvm import writeclass
from enjarify.jvm.optimization import options
with tempfile.TemporaryDirectory() as t:
    t=Path(t);out=t/'classes';out.mkdir();host=t/'android.jar'
    with ZipFile(cache/'deps/api28.jar') as src,ZipFile(host,'w') as dst:
        for n in src.namelist():
            if n.startswith(('android/','com/android/internal/','org/json/','libcore/')) and n.endswith('.class') and n!='android/app/Service.class':dst.writestr(n,src.read(n))
    cp=os.pathsep.join(map(str,(out,host)))
    subprocess.run(['java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',cp,'-d',out,*H.joinpath('stubs').rglob('*.java')],check=True)
    selected={'<clinit>','<init>','started','destroyed','activeService','field','matches','isPassive','install','protectsOther','explicitOther'}
    with ZipFile(mpp) as z:
        defs=[c for c in DexFile(z.read('nicoid/helpers.mpe')).classes if c.name==b'e/e/a/PlaybackTabReturn']
    assert len(defs)==1
    c=defs[0];c.parseData();c.data.methods=[m for m in c.data.methods if m.id.name.decode() in selected]
    f=out/'e/e/a/PlaybackTabReturn.class';f.write_bytes(writeclass.toClassFile(c,options.NONE))
    subprocess.run(['java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',cp,'-d',out,H/'PlaybackCrossTabCases.java'],check=True)
    subprocess.run(['java','-Xverify:all','-cp',cp,'e.e.a.PlaybackCrossTabCases'],check=True)
