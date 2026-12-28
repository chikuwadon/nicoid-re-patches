"""Host tests of selected current interaction helpers using real candidate DEX.

The old full workflows remain historical tests for earlier UI contracts. Only
interactions proven here are migrated. All untouched fixtures stay available.
"""
import ast
import os
from pathlib import Path
import subprocess

OWNERS={'Dev117','Dev119','PlaylistUrlParser','VideoMenu274','AppResume253'}
EXACT={'e/e/a/ListActions$Action'}
METHODS={
    'Dev119': {'shouldRetain'},
    'VideoMenu274': {'publish','nativeId','settingId','lambda$0','lambda$1','lambda$2','lambda$3'},
    'AppResume253': {'<clinit>','prepareReturn'},
}


def select_methods(owner,c):
    if owner not in METHODS:
        return
    c.parseData()
    targets=METHODS[owner]
    c.data.methods=[m for m in c.data.methods if m.id.name.decode() in targets]
    if {m.id.name.decode() for m in c.data.methods}!=targets:
        raise ValueError('current interaction helper method missing: '+owner)


def source_dict(path, name):
    tree=ast.parse(path.read_text(encoding='utf8'))
    (node,)=(
        n for n in tree.body if isinstance(n,ast.Assign)
        and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)
        and n.targets[0].id==name
    )
    return ast.literal_eval(node.value)


def put(folder,name,source):
    p=folder/name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(source,encoding='utf8')
    return p


def stub(folder,name,source):
    pkg,cls=name.rsplit('.',1)
    return put(folder,Path(*pkg.split('.'))/(cls+'.java'),'package '+pkg+';\n'+source)


def run_group(folder,cp,files,owners):
    subprocess.run(['javac','-cp',cp,'-d',folder,*files],check=True,timeout=30)
    for owner in owners:
        subprocess.run(['java','-Xverify:all','-cp',os.pathsep.join((str(folder),cp)),owner],check=True,timeout=15)


def run_interaction_cases(rev,tmp,cp):
    source=rev.parents[1]/'porting/tests'
    folder=tmp/'current-cache-url';folder.mkdir()
    files=[source/'Regression136.java',rev/'v1.10.4/PlaylistUrlParserTest.java']
    # The original Lifecycle136 truth table, but calls actual DEX.
    files.append(put(folder,'ScreenOff136.java','''
public class ScreenOff136 {
 public static void main(String[] args) {
  for(int flags=0;flags<16;flags++) {
   boolean enabled=(flags&1)!=0,interactive=(flags&2)!=0,playing=(flags&4)!=0,finishing=(flags&8)!=0;
   if(e.e.a.Dev119.shouldRetain(enabled,interactive,playing,finishing)!=(flags==5))
    throw new AssertionError("screen-off truth table "+flags);
  }
  System.out.println("PASS current screen-off truth table: 16 cases");
 }
}
'''))
    run_group(folder,cp,files,['e.e.a.Regression136','e.e.a.PlaylistUrlParserTest','ScreenOff136'])

    folder=tmp/'current-menu';folder.mkdir()
    old=rev/'v2.0.6-dev.13/tests'
    stubs=source_dict(old/'menu_test.py','SOURCES')
    # Android has always taken Context and a real listener interface. The
    # original Java-only fixtures used shortened spellings. Preserve the
    # preference and account spies, use actual projected Action instead.
    del stubs['e.e.a.ListActions']
    stubs['android.content.Context']='public class Context {}'
    stubs['android.app.Activity']=stubs['android.app.Activity'].replace('class Activity {','class Activity extends android.content.Context {')
    for n,fn in (('MenuOptions119','prefs'),('MenuEditor120','order')):
        v=stubs['e.e.a.'+n]
        stubs['e.e.a.'+n]=v.replace(fn+'(android.app.Activity a) {',fn+'(android.content.Context c) { android.app.Activity a=(android.app.Activity)c;')
    stubs['android.view.MenuItem']=stubs['android.view.MenuItem'].replace('Click listener','OnMenuItemClickListener listener').replace('interface Click { boolean click(', 'interface OnMenuItemClickListener { boolean onMenuItemClick(')
    files=[stub(folder,key,text) for key,text in stubs.items()]
    fixture=(old/'VideoMenu274Test.java').read_text(encoding='utf8')
    # Menu id=7 is now the popup action; native id=9 order=5 is the
    # Watch Later/mylist-add operation (registered 0x46e4 in MenuOptions119).
    # The removed old contextual alias is still checked by the old runner.
    old_expected='equal(VideoMenu274.nativeId(new Item(9, 2, "Popup")), 9);\n        equal(VideoMenu274.nativeId(new Item(9, 5, "Remove from mylist")), REMOVE_MYLIST);'
    if fixture.count(old_expected)!=1:raise ValueError('old menu ID fixture changed')
    fixture=fixture.replace(old_expected,
        'equal(VideoMenu274.nativeId(new Item(7, 2, "Popup")), 9);\n'
        '        equal(VideoMenu274.nativeId(new Item(9, 2, "Other")), 7);\n'
        '        equal(VideoMenu274.nativeId(new Item(9, 5, "Watch later")), 0x46e4);')
    fixture=fixture.replace('ListActions.Action','ListActions$Action').replace('Click listener','OnMenuItemClickListener listener').replace('Click next','OnMenuItemClickListener next').replace('.listener.click(','.listener.onMenuItemClick(')
    files.append(put(folder,'VideoMenu274Test.java',fixture))
    run_group(folder,cp,files,['e.e.a.VideoMenu274Test'])

    folder=tmp/'current-resume-intent';folder.mkdir()
    stubs=source_dict(rev/'v2.0.6-dev.11/tests/run_resume_test.py','stubs')
    needed=('android.content.Context','android.app.Activity','android.app.Service',
        'android.content.Intent','android.os.Looper','android.os.Handler')
    files=[stub(folder,key,stubs[key]) for key in needed]
    files.append(put(folder,'ResumeIntentCurrent.java','''
import android.app.Service;
import android.content.Intent;
import e.e.a.AppResume253;
import java.lang.reflect.Field;
public class ResumeIntentCurrent {
 static void check(boolean ok,String reason){if(!ok)throw new AssertionError(reason);}
 public static void main(String[] args)throws Exception {
  Service owner=new Service(),other=new Service();
  Field active=AppResume253.class.getDeclaredField("fullscreenOwner");active.setAccessible(true);
  active.set(null,owner);
  Intent pending=new Intent().putExtra("nicoid_portrait_restore",true);
  AppResume253.prepareReturn(owner,pending);
  check(pending.getBooleanExtra("isFullScreen",false),"owner fullscreen");
  check(pending.getBooleanExtra("isLandscape",false),"owner landscape");
  check(pending.getBooleanExtra("nicoid_fullscreen_handoff208",false),"native handoff");
  check(!pending.getBooleanExtra("nicoid_portrait_restore",true),"no later portrait reset");
  Intent unrelated=new Intent().putExtra("nicoid_portrait_restore",true);
  AppResume253.prepareReturn(other,unrelated);
  check(!unrelated.getBooleanExtra("isFullScreen",false),"unrelated owner unchanged");
  check(unrelated.getBooleanExtra("nicoid_portrait_restore",false),"unrelated portrait unchanged");
  active.set(null,null);Intent manual=new Intent();AppResume253.prepareReturn(owner,manual);
  check(!manual.getBooleanExtra("isFullScreen",false),"manual unaffected");
  System.out.println("PASS current resume intent owner isolation: 7 conditions");
 }
}
'''))
    run_group(folder,cp,files,['ResumeIntentCurrent'])
