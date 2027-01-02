"""Portable no-donor owner; old source proof kept, final actual raw immutable."""
import os,sys,json,shutil,zipfile,io
from pathlib import Path
from owner import checked_file
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v2.7.3-dev.117/tests'));sys.path.insert(0,str(HERE/'tests'))
from verify_state_full import verify,sha,need
class StateFullOwner:
 def __init__(self,root,parent,accepted):
    self.root=Path(root);self.data=d=json.loads((HERE/'state-full-ownership.json').read_text());self.parent=parent
    need(d['schema']==1 and d['accepted_candidate']==accepted and d['public_parent_sha256']==parent['sha256'] and d['no_runtime_donor'] and d['new_methods']==10 and d['full_types_added']==2,'exact approved successor')
    for name,pin in [('tests/verify_state_full.py','owner_proof_sha256'),('tests/state_full_effects.py','effects_sha256'),('state-native-receipt.json','native_receipt_sha256')]:
        need(sha(HERE/name)==d[pin],'strict current proof tooling '+name)
    self.defs={f'Le/e/a/{n};' for n in d['owners']};self.full=self.defs.copy()
    need(self.defs=={'Le/e/a/PlaybackTransfer221;','Le/e/a/PopupReturn244;'},'strict selected type scope')
    for r in d['sources']:
        checked_file(self.root,{k:r[k] for k in ('path','sha256')});need(sha(self.root/r['prior_path'])==r['prior_sha256'],'exact predecessor source')
    for r in d['compile_only_sources']:checked_file(self.root,r)
 def final(self,actual):
    actual=Path(actual)/'e/e/a'
    for n,row in self.data['owners'].items():need(sha(actual/(n+'.smali'))==row['actual_sha256'],'entire accepted runtime owner unchanged '+n)
    for row in self.data['adapters'].values():
        for name,pin in [('actual','actual_sha256'),('alias_duplicate','duplicate_sha256')]:need(sha(actual/(row[name]+'.smali'))==row[pin],'accepted natural callback runtime immutable')
 def compile_native(self,cache,area,support,run):
    area.mkdir();p=area/'program';p.mkdir();sources=[checked_file(self.root,r) for r in self.data['compile_only_sources']]
    run('java','-Xmx200m','-jar',cache/'deps/ecj.jar','-8','-g:none','-proc:none','-nowarn','-cp',os.pathsep.join(map(str,[cache/'deps/api28.jar',*support])),'-d',p,*sources)
    need({x.relative_to(p).as_posix():sha(x) for x in p.rglob('*.class')}==self.data['classes']['native'],'exact compile-only ABI inventory; never program output')
    return p
 def verify_native_actual(self,parent_mpp,area,run,cp):
    area.mkdir();d=json.loads((HERE/'state-native-receipt.json').read_text())
    with zipfile.ZipFile(parent_mpp) as z:
        (area/'native.dex').write_bytes(z.read('nicoid/method-delta.dex'))
        with zipfile.ZipFile(io.BytesIO(z.read('nicoid/cast-sdk.zip'))) as zz:(area/'nested.dex').write_bytes(zz.read('sdk-3.dex'))
    v='Lcom/devbrackets/android/exomedia/ui/widget/VideoView;';e='Lcom/devbrackets/android/exomedia/core/video/exo/ExoVideoDelegate;';l='Le/e/a/LandscapeDivider;'
    for file,targets in [('native',v+','+e),('nested',l)]:
        out=area/file;run('java','-Xmx200m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes',targets,area/(file+'.dex'),'-o',out)
    for key,name,root in [('VideoViewDelta',v,'native'),('ExoVideoDelegate',e,'native'),('LandscapeDivider',l,'nested')]:
        f=area/root/(name[1:-1]+'.smali');need(sha(f)==d['selected_actual'][key]['sha256'],'exact public/approved native/nested witness '+key)
    # Original stock-only declarations are separately owner-attested by the
    # authorized original stock receipt and rechecked in representative actual
    # stock APK QA. They are not redistributed to CI.
 def compile(self,cache,work,support,run,cp,parent_mpp=None):
    work.mkdir();native=self.compile_native(cache,work/'native',support,run)
    if parent_mpp is not None:self.verify_native_actual(parent_mpp,work/'native-witness',run,cp)
    result={}
    for key,debug in [('standard','-g:lines,source'),('vars','-g:lines,source,vars')]:
        area=work/key;area.mkdir();p=area/'program';p.mkdir();ss=[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in self.data['sources']]
        s=[native,*support]
        run('java','-Xmx320m','-jar',cache/'deps/ecj.jar','-8','-nowarn',debug,'-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',p,*ss)
        need({x.relative_to(p).as_posix():sha(x) for x in p.rglob('*.class')}==self.data['classes'][key],'exact current isolated JVM classes '+key)
        dex=area/'dex';dex.mkdir();cmd=['java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
        for x in s:cmd.extend(['--classpath',x])
        run(*cmd,'--output',dex,*[p/x for x in sorted(self.data['classes'][key])])
        need({x.name for x in dex.iterdir()}=={'classes.dex'} and sha(dex/'classes.dex')==self.data['dex_sha256'][key],'exact isolated dual D8 projections '+key)
        dec=area/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec);result[key]=dec
    return result
 def verify(self,cache,work,support,actual,previous,run,cp,parent_mpp=None):
    self.final(actual);r=self.compile(cache,work,support,run,cp,parent_mpp)
    verify(HERE.parent,actual,r['standard'],r['vars'],previous,self.data)
    return r
