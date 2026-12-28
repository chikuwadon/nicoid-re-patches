"""Run current regression contracts on the exact private build; do not rebuild an MPP.

Only publicly redistributable tool inputs may be cached. The MPP, extracted DEX
and disassembly live outside the input cache. Run with the same verified input
cache used by the source-only builder. This is a host test, not device evidence.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
REVS = ROOT / 'porting/revisions'
ENJARIFY = 'f2db0563aa83885ce6e6acd5b7dc9a8a1a1e1987'
ZIP_SHA = '3d5c4672569a1d8d16b6335a7635bc35b403876590b29f544c3cd1fdb13791ca'
CACHE_MANIFEST = REVS / 'v2.6.3-dev.4/inputs.json'
LOGIN = 'com/sauzask/nicoid/ModernLoginActivity'
BASE = 'e/e/a/'
HELPERS = ['ThemeChoice$1','ScrollingComments267','NicoliveCommentsView','NicoliveService','NicoliveService$2',
           'CommentRate221','Nicoad190','SettingsBackup','SettingsBackup$Picker','RowDates194','UiStrings','SettingsValueStyle246',
           'SettingsValueStyle246$Row','VideoMenu274','MenuEditor120','ListActions','DownloadActions116',
           'MenuOptions119','VideoTitleOverrides','UploaderMenu277','SettingsCategories241','SettingsLabels252','TabRoutes228']
SDK = ['LandscapeDivider']


def run(*args):
    subprocess.run(list(map(str,args)),check=True)


def check_hash(path, expected):
    with path.open('rb') as f:
        actual = hashlib.file_digest(f,'sha256').hexdigest()
    if actual != expected:
        raise ValueError(f'input hash mismatch: {path.name}')


def verified_projector(cache):
    archive = cache / ('test-enjarify-' + ENJARIFY + '.zip')
    if not archive.exists():
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            downloaded = Path(tmp) / 'download'
            run('curl','--proto','=https','--proto-redir','=https','--retry','2','--max-time','90','-fsSL',
                'https://codeload.github.com/google/enjarify/zip/'+ENJARIFY,'-o',downloaded)
            check_hash(downloaded, ZIP_SHA)
            os.replace(downloaded,archive)
    check_hash(archive, ZIP_SHA)
    # zipimport; no extraction or execution of repository scripts.
    return archive / ('enjarify-' + ENJARIFY)


def verify_methods(folder):
    # A class may back several flows; read each disassembly once.
    from functools import cache
    @cache
    def source(filename):
        return (folder/(filename+'.smali')).read_text(encoding='utf8')
    def method(class_name, name):
        filename = class_name if '/' in class_name else BASE + class_name
        data = source(filename)
        matches = re.findall(
            r'^\.method (?:[^\n]* )?'+re.escape(name)+r'\([^\n]*\n([\s\S]*?)^\.end method',data,re.M)
        if len(matches)!=1:
            raise ValueError(f'{class_name}.{name}: expected one method; got {len(matches)}')
        return matches[0]
    def ordered(obj, name, *terms):
        body = method(obj,name)
        pos=0
        for term in terms:
            at=body.find(term,pos)
            if at<0:
                raise ValueError(f'{obj}.{name}: missing/out-of-order {term}')
            pos=at+len(term)
        return body
    for owner, entry in ((LOGIN,'onCreate'),('Nicoad190','open')):
        body=ordered(owner,entry,'WebViewSecurityPolicy;->apply(', '->setJavaScriptEnabled(', '->loadUrl(')
        if body.count('WebViewSecurityPolicy;->apply(')!=1: raise ValueError('multiple policy applications: '+owner)
    ad=method('Nicoad190','open')
    if not re.search(
        r'sget (v\d+), Landroid/os/Build\$VERSION;->SDK_INT:I\s+const/16 (v\d+), 0x15\s+'
        r'if-lt \1, \2, (:\w+)\s+invoke-virtual \{[^}]+\}, '
        r'Landroid/webkit/WebSettings;->setMixedContentMode\(I\)V\s+\3(?=\s)',ad):
        raise ValueError('Nicoad mixed-content setter lost SDK guard')
    ordered('ThemeChoice$1','onTrimMemory','0x28','if-lt','->evictAll()','->evictAll()')
    ordered('ThemeChoice$1','onLowMemory','0x50','->onTrimMemory(I)')
    ordered('CommentRate221','viewHint','SDK_INT','0x23','if-lt','if-lez')
    ordered('ScrollingComments267','drawEntry','if-eqz p6','->setTextSize(F)','if-eq','->setColor(I)','->setAlpha(I)','->drawText(')
    ordered('NicoliveCommentsView','onDraw','->commentPlaying()','->commentEpoch()','->postInvalidateOnAnimation()')
    ordered('NicoliveService','requestCommentWake','if-nez', '->postDelayed(', 'if-nez')
    ordered('NicoliveService$2','run','->commentPlaying()', '->commentEpoch()', '->commentTimestamp(', '->poll()')
    ordered('LandscapeDivider','route','->getDecorView()', 'WeakReference;->get()', '->getRootView()', '->touch(')
    ordered('LandscapeDivider','endDrag','->removeCallbacks(', '->setRatio(', '->applyWidth(')
    ordered('LandscapeDivider','queueResize','->scheduled:Z','->postOnAnimation(', '->postDelayed(')
    ordered('RowDates194','format','UiStrings;->translate(')
    ordered('VideoMenu274','publish','MenuEditor120;->order(', 'List;->sort(', 'Menu;->clear(')
    ordered('MenuEditor120','order','->normalize(', '->placeInOrder(')
    ordered('DownloadActions116','addQueueAction','VideoTitleOverrides;->actionLabel(')
    ordered('SettingsCategories241','locate','"app_lang"')
    ordered('SettingsCategories241','isRedundantSleep','"player_lang"')
    application=method('SettingsCategories241','apply')
    if 'SharedPreferences$Editor;' in application or not all(x in application for x in
        ('->movePreference(', '->removePreference(', '->removeEmptyLanguageCategory(')):
        raise ValueError('settings regrouping must be presentation-only')
    ordered('TabRoutes228','switchPage','UiStrings;->translate(', '->setTitle(', 'TabChrome228;->bar(')
    for owner, terms in {
        'SettingsLabels252':('->recreate(',),
        'SettingsValueStyle246$Row':('0x7f03005e',),
        'MenuOptions119':('0x46e5',),
        'UploaderMenu277':('MenuOptions119;->key(', 'SharedPreferences;->getBoolean(',
            '"videoUserId"', '"channelVideoURL"', '->watchUrl('),
        'ListActions':('DownloadActions116;->complete(',),
        'SettingsValueStyle246':('NgCommentSettings;->lengthSummary(', '"nicoid_filter_list"',
            '"double_tap_seek_seconds"', '"cache_dir"', '"mp4_tree_uri"', '"popup_info_position"', '->storageSummary(', '->setDialogTitle(', 'Change the app', 'Sign-in details saved', 'Save location: '),
        'SettingsBackup$Picker':('BackupExport262;->createBytes(', 'BackupExport262;->picked(', 'PlaylistBackup213;->restore('),
        'VideoTitleOverrides':('UploaderMenu277;->label(', 'Play next', 'Add to queue'),
        'UiStrings':('"Posted"','"Watched"'),
    }.items():
        value=source(BASE+owner)
        missing=[t for t in terms if t not in value]
        if missing: raise ValueError(f'{owner}: missing current contract {missing}')



def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mpp',type=Path,required=True)
    p.add_argument('--cache',type=Path,required=True)
    args=p.parse_args()
    src=args.mpp.resolve(strict=True);cache=args.cache.resolve(strict=True)
    manifest=json.loads(CACHE_MANIFEST.read_text())
    jars=[k for k in sorted(manifest) if k.startswith('new/') and k.endswith('.jar')]
    for name in [*jars,'deps/ecj.jar','deps/api28.jar']: check_hash(cache/name,manifest[name]['sha256'])
    projector=verified_projector(cache)
    framework=cache/'deps/api28.jar'
    with tempfile.TemporaryDirectory() as temp:
        tmp=Path(temp);workspace=tmp/'smali';workspace.mkdir()
        cp=os.pathsep.join(str(cache/k) for k in jars)
        selected=[LOGIN, *(BASE+c for c in HELPERS+SDK)]
        run(sys.executable,'-B',REVS/'v2.6.4-dev.6/qa/backup-host/run.py',src,projector,cache/'deps/ecj.jar',
            framework,framework,'current',workspace,cp,','.join(selected))
        verify_methods(workspace)
    if not __debug__: raise RuntimeError('host model assertions must be enabled')
    for model in ('platform246','frames','livedraw','split','live'):
        run(sys.executable,'-B',REVS/'v2.4.6-dev.3'/f'{model}.py')
    print('PASS: current packaged DEX (host business logic, call-site wiring) and independent behavioral models',flush=True)


if __name__=='__main__':
    main()
