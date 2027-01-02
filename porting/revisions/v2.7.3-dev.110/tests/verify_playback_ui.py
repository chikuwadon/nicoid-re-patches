"""Exact current selected icon and inset source scopes; no runtime donor."""
from pathlib import Path
import hashlib,importlib.util,re
H=Path(__file__).resolve().parents[2]
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
v=load('p5_prior_typed',H/'v2.7.3-dev.109/tests/proof_engine.py')
w=load('p5_prior_instance',H/'v2.7.3-dev.108/tests/verify_playlist_complete.py')
def need(ok,msg):
    if not ok:raise ValueError(msg)
sha=lambda x:hashlib.sha256(x.encode()).hexdigest()
ICON={'PlayerIcons':{'<clinit>()V','<init>()V','access$0(Landroid/content/Context;)Landroid/app/Activity;','access$1(Landroid/view/View;Ljava/lang/String;)Landroid/view/View;','access$2()Ljava/util/Map;','access$3(Landroid/view/View;Ljava/lang/String;)V','find(Landroid/view/View;Ljava/lang/String;)Landroid/view/View;','gestureIcon(I)Landroid/graphics/drawable/Drawable;','lambda$0(Landroid/view/View;Landroid/view/View;IIIIIIII)V','lambda$1(Landroid/view/View;)V','miniIcon(Landroid/content/Context;Ljava/lang/String;)Landroid/graphics/drawable/Drawable;','symbol(Landroid/view/View;Ljava/lang/String;)V','tablet(Landroid/view/View;Z)V'},'PlayerIcons$Icon':{'<init>(Ljava/lang/String;Z)V','getOpacity()I','setColorFilter(Landroid/graphics/ColorFilter;)V'}}
INSETS={'NormalVideoInsets':{'<clinit>()V','<init>()V','clear(Landroid/view/View;)V','requiredMargin(IIII)I','schedule(Landroid/view/View;)V'},'NormalVideoInsets$Alignment':{'<init>(Landroid/view/View;)V','onPreDraw()Z','onViewAttachedToWindow(Landroid/view/View;)V','onViewDetachedFromWindow(Landroid/view/View;)V','remove(Landroid/view/View;)V'}}
ALIAS={'PlayerIcons$3':'PlayerIcons$0','PlayerIcons$4':'PlayerIcons$1','PlayerIcons$5':'PlayerIcons$2'}
def verify_icons(g,a):
    rows={};adapters={}
    for old,new in ALIAS.items():
        actual=(a/(new+'.smali')).read_text();gen=(g/(old+'.smali')).read_text()
        need(gen.replace('Le/e/a/'+old+';','Le/e/a/'+new+';')==actual,'exact release D8 SAM raw alias '+old)
        adapters[old]={'actual':new,'actual_sha256':sha(actual),'generated_sha256':sha(gen)}
    for n,keys in ICON.items():
        am=v.methods((a/(n+'.smali')).read_text());gm=v.methods((g/(n+'.smali')).read_text())
        need(keys<=set(am)&set(gm),'icon selected ABI')
        for k in sorted(keys):
            x,y=am[k],gm[k];need(v.canonical(x)==v.canonical(y),'selected exact icon source '+n+' '+k)
            rows[n+'->'+k]={'actual_sha256':sha(x),'generated_sha256':sha(y)}
    need(len(rows)==16 and len(adapters)==3,'exact icon scope')
    print('PASS three complete PlayerIcons natural D8 adapter types, 16 selected exact current methods',flush=True)
    return {'methods':rows,'adapters':adapters}
def verify_insets(g,a):
    rows={};M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
    for n,keys in INSETS.items():
        x=(a/(n+'.smali')).read_text();y=(g/(n+'.smali')).read_text()
        am=v.methods(x);gm=v.methods(y)
        need(keys<=set(am)&set(gm),'inset selected ABI')
        if n.endswith('$Alignment'):
            need(set(am)==set(gm)==keys and v.nd(M.sub('',x))==v.nd(M.sub('',y)),'Alignment complete metadata/field ABI')
        for k in sorted(keys):
            old,new=am[k],gm[k];num=0
            if k=='onPreDraw()Z':
                # Guard remains present in the actual and compiled body; both
                # have the exact same ordered call/field/branch effects.
                for body in (old,new):
                    q=v.nd(body);need(any('->SDK_INT:I' in l for l in q) and any('0x1e' in l for l in q) and sum('WindowInsets$Type;->statusBars()I' in l for l in q)==1 and sum('WindowInsets;->getInsets(I)Landroid/graphics/Insets;' in l for l in q)==1,'guarded API30 path')
                ax,gy=w.proof(old),w.proof(new);need(ax==gy,'alignment exact ordered paths');num=len(ax[1][0]);need(num==16,'alignment exhaustive path count')
            else:need(v.canonical(old)==v.canonical(new),'selected exact inset method '+k)
            rows[n+'->'+k]={'actual_sha256':sha(old),'generated_sha256':sha(new),'paths':num}
    need(len(rows)==10,'inset method scope')
    print('PASS complete NormalVideoInsets Alignment 5 methods incl 16 ordered pre-draw paths; five exact selected outer methods; API30 guard retained',flush=True)
    return rows
