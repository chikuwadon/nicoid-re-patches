"""Compare the actual old/new selection leaf DEX through explicit boundary doubles."""
import argparse,hashlib,importlib.util,json,os,re,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
HERE=Path(__file__).resolve().parent
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
PINS={'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90',
      'b9ce082a1576c08bf650d237ea4f4dbc8e305aa92e44f359e476e624603ac7ff'}
HELPER='SelectionLogic280'
STUBS={
 'android/content/Context.java':"""package android.content;import java.util.*;public class Context {public int mode;public static final List<String> events=new ArrayList<>(); public static void ev(String text){events.add(text);}}""",
 'android/content/Intent.java':"""package android.content;public class Intent {public boolean value;public int mode;public boolean getBooleanExtra(String key,boolean def){Context.ev("intentExtra:"+key+":"+def);if(mode==7)throw new IllegalStateException();return value;}}""",
 'android/app/Activity.java':"""package android.app;import android.content.*;public class Activity extends Context {public Intent first,second;public int reads;public Intent getIntent(){ev("intent:"+(reads++));if(mode==8)throw new IllegalStateException();return reads==1?first:second;}}""",
 'android/view/ViewParent.java':'package android.view;public interface ViewParent { ViewParent getParent(); }',
 'android/view/View.java':"""package android.view;import android.content.Context; public class View { public final String name;public final Context context; public ViewParent parent,secondParent;public boolean switchParent;int reads;public boolean enabled,selected; public float alpha; public int visibility;public Object tag,anchor;
 public View(Context c,String n){context=c;name=n;}public ViewParent getParent(){Context.ev("parent:"+name+":"+reads);return switchParent&&reads++>0?secondParent:parent;}public Context getContext(){Context.ev("context:"+name);return context;}
 public boolean isEnabled(){Context.ev("enabled:"+name+":"+enabled);return enabled;}public void setEnabled(boolean x){Context.ev("setEnabled:"+name+":"+x);if(context.mode==1)throw new IllegalStateException();enabled=x;}public float getAlpha(){Context.ev("alpha:"+name+":"+Float.floatToIntBits(alpha));return alpha;}public void setAlpha(float x){Context.ev("setAlpha:"+name+":"+Float.floatToIntBits(x));if(context.mode==2)throw new IllegalStateException();alpha=x;}
 public int getVisibility(){Context.ev("vis:"+name+":"+visibility);if(context.mode==3)throw new IllegalStateException();return visibility;}public void setVisibility(int x){Context.ev("setVis:"+name+":"+x);if(context.mode==4)throw new IllegalStateException();visibility=x;}
 public Object getTag(){Context.ev("tag:"+name);return tag;}public Object getTag(int k){Context.ev("tag:"+name+":"+k);return anchor;}public void setTag(int k,Object x){Context.ev("setTag:"+name+":"+k+":"+x);if(context.mode==5)throw new IllegalStateException();anchor=x;}
 public String toString(){return name;}}""",
 'android/view/ViewGroup.java':"""package android.view;import java.util.*;import android.content.Context; public class ViewGroup extends View implements ViewParent {public final List<View> children=new ArrayList<>();public ViewGroup(Context c,String n){super(c,n);}public int getChildCount(){Context.ev("children:"+name+":"+children.size());return children.size();}public View getChildAt(int i){Context.ev("child:"+name+":"+i);return children.get(i);}}""",
 'android/widget/LinearLayout.java':'package android.widget;public class LinearLayout extends android.view.ViewGroup {public LinearLayout(android.content.Context c,String n){super(c,n);}}',
 'android/widget/FrameLayout.java':'package android.widget;public class FrameLayout extends android.view.ViewGroup {public FrameLayout(android.content.Context c,String n){super(c,n);}}',
 'android/widget/TextView.java':"""package android.widget;import android.content.Context;public class TextView extends android.view.View {public CharSequence text;public TextView(Context c,String n){super(c,n);}public CharSequence getText(){Context.ev("getText:"+name+":"+text);return text;}public void setText(CharSequence t){Context.ev("setText:"+name+":"+t);if(context.mode==6)throw new IllegalStateException();text=t;}}""",
 'android/widget/CompoundButton.java':'package android.widget;public class CompoundButton extends TextView {public CompoundButton(android.content.Context c,String n){super(c,n);}}',
 'e/e/a/BulkSelection.java':"""package e.e.a;import android.content.Context;public class BulkSelection {public static String countText(Context c,int n){Context.ev("countText:"+n);if(c.mode==7)throw new IllegalStateException();return "count"+n;}}""",
 'e/e/a/ListSignal264.java':"""package e.e.a;import android.content.Context;import android.widget.TextView;public class ListSignal264 {public static void changed(TextView v,CharSequence text){Context.ev("changed:"+v+":"+text);v.setText(text);}}""",
 'e/e/a/PlaylistVisualD2.java':"""package e.e.a;import android.content.Context;import android.widget.LinearLayout;public class PlaylistVisualD2 {public static void enabled(LinearLayout v,int n,boolean b){Context.ev("visualEnabled:"+v+":"+n+":"+b);if(v.context.mode==7)throw new IllegalStateException();}}""",
 'e/e/a/SelectionD4$Anchor.java':"""package e.e.a;import android.content.Context;public class SelectionD4$Anchor {public int clears;public boolean fail;public void clear(){Context.ev("anchorClear:"+clears++);if(fail)throw new IllegalStateException();}public String toString(){return "anchor:"+clears;}}""",
 'e/e/a/SelectionBoundary.java':"""package e.e.a;import android.content.Context;import android.view.View;public class SelectionBoundary {public static void a11y(View v,boolean b){Context.ev("a11y:"+v+":"+b);if(v.context.mode==7)throw new IllegalStateException();v.selected=b;}public static void apply(boolean b){Context.ev("apply:"+b);}}"""
}
FIELDS={
 'SelectionD4':[],
 'SelectionD4$Header':['all','capacity','clear','count','hidden','was'],
 'PlaylistCatalogD2':['host','catalogCount'],
 'CatalogReorder98':['d2','selecting','selectionBar','status','selection']
}
SUPPORT={
 'SelectionD4':""".method static a11y(Landroid/view/View;Z)V
    .registers 2
    invoke-static {p0,p1}, Le/e/a/SelectionBoundary;->a11y(Landroid/view/View;Z)V
    return-void
.end method""",
 'SelectionD4$Header':""".method constructor <init>(Landroid/content/Context;Landroid/widget/TextView;Landroid/widget/TextView;Landroid/widget/TextView;)V
    .registers 6
    const-string v0, "header"
    invoke-direct {p0,p1,v0}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;Ljava/lang/String;)V
    iput-object p2,p0,Le/e/a/SelectionD4$Header;->all:Landroid/widget/TextView;
    iput-object p3,p0,Le/e/a/SelectionD4$Header;->clear:Landroid/widget/TextView;
    iput-object p4,p0,Le/e/a/SelectionD4$Header;->count:Landroid/widget/TextView;
    const/4 v0,-0x1
    iput v0,p0,Le/e/a/SelectionD4$Header;->was:I
    return-void
.end method""",
 'PlaylistCatalogD2':""".method constructor <init>(Le/e/a/CatalogReorder98;Landroid/widget/TextView;)V
    .registers 3
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1,p0,Le/e/a/PlaylistCatalogD2;->host:Le/e/a/CatalogReorder98;
    iput-object p2,p0,Le/e/a/PlaylistCatalogD2;->catalogCount:Landroid/widget/TextView;
    return-void
.end method

.method apply(Z)V
    .registers 2
    invoke-static {p1},Le/e/a/SelectionBoundary;->apply(Z)V
    return-void
.end method""",
 'CatalogReorder98':""".method constructor <init>(Landroid/widget/TextView;Landroid/widget/LinearLayout;ZLjava/util/LinkedHashSet;)V
    .registers 5
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1,p0,Le/e/a/CatalogReorder98;->status:Landroid/widget/TextView;
    iput-object p2,p0,Le/e/a/CatalogReorder98;->selectionBar:Landroid/widget/LinearLayout;
    iput-boolean p3,p0,Le/e/a/CatalogReorder98;->selecting:Z
    iput-object p4,p0,Le/e/a/CatalogReorder98;->selection:Ljava/util/LinkedHashSet;
    return-void
.end method"""
}
def main():
 p=argparse.ArgumentParser()
 for n in ('baseline','candidate','cache','repo'):p.add_argument(n,type=Path)
 p.add_argument('--probe',action='store_true');p.add_argument('--manifest',type=Path);a=p.parse_args()
 base,cand,cache,repo=(getattr(a,n).resolve() for n in ('baseline','candidate','cache','repo'))
 need(sha(base) in PINS,'unreviewed baseline')
 spec=importlib.util.spec_from_file_location('runtime_oracle',repo/'porting/revisions/v2.7.3-dev.3/tests/verify_runtime_logic_parity.py')
 prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev);selected,run=prev.selected,prev.run
 manifest=json.loads((a.manifest or HERE.parent/'selection-logic.json').read_text())
 methods={typ[7:-1]:rows for typ,rows in manifest['methods'].items()}
 sys.path.insert(0,str(repo/'porting/tests'));from current_runtime_regression import test_inputs,CACHE_MANIFEST
 projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
 def extract(inp,work,inventory):
  work.mkdir(parents=True);dex=work/'source.dex';out=work/'raw'
  if inp.suffix=='.dex':dex.write_bytes(inp.read_bytes())
  else:
   with ZipFile(inp) as z:need(z.testzip() is None,'CRC');dex.write_bytes(z.read('nicoid/helpers.mpe'))
  run('java','-Xmx240m','-cp',str(cache/'new/*'),'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in sorted(inventory)),dex,'-o',out)
  folder=out/'e/e/a';need({x.stem for x in folder.glob('*.smali')}==inventory,'extract inventory')
  return folder
 def project(inp,work,new,old_actual=None):
  inventory=set(methods)|({HELPER} if new else set())
  if not new or not a.probe: inventory.add('CatalogReorder98')
  actual=extract(inp,work/'input',inventory)
  reduced=work/'slice/e/e/a';reduced.mkdir(parents=True)
  for name,fields in FIELDS.items():
   file=actual/(name+'.smali')
   if not file.exists() and a.probe:file=old_actual/(name+'.smali')
   s=file.read_text()
   rows=methods.get(name,{})
   b=selected(s,rows) if rows else {}
   need(all(h(v)==rows[k]['after' if new else 'before'] for k,v in b.items()),'actual leaf pin drift '+name)
   head='\n'.join(next(l for l in s.splitlines() if l.startswith(x)) for x in ('.class ','.super '))
   actual_fields=[l for l in s.splitlines() if l.startswith('.field ') and l.split(' = ',1)[0].rsplit(' ',1)[-1].split(':',1)[0] in fields]
   need(len(actual_fields)==len(fields),'owner field inventory '+name)
   (reduced/(name+'.smali')).write_text(head+'\n\n'+'\n'.join(actual_fields)+'\n\n'+SUPPORT[name]+'\n\n'+'\n\n'.join(b.values())+'\n')
  if new:
   f=actual/(HELPER+'.smali');need(sha(f)==manifest['generated_sha256'],'generated helper pin');(reduced/f.name).write_bytes(f.read_bytes())
  dex=work/'slice.dex';run('java','-Xmx200m','-cp',str(cache/'new/*'),'com.android.tools.smali.smali.Main','a','-a','26','-j','1',work/'slice','-o',dex)
  sys.path.insert(0,str(projector));from enjarify.parsedex import DexFile
  from enjarify.jvm import writeclass
  from enjarify.jvm.optimization import options
  jar=work/'projected.jar';classes=set()
  with ZipFile(jar,'w',ZIP_STORED) as z:
   for c in DexFile(dex.read_bytes()).classes:
    n=c.name.decode('ascii');c.parseData();z.writestr(n+'.class',writeclass.toClassFile(c,options.NONE));classes.add(n)
  need(classes=={'e/e/a/'+n for n in FIELDS}|({'e/e/a/'+HELPER} if new else set()),'projection inventory')
  return jar,actual
 with tempfile.TemporaryDirectory(prefix='nre-selection-logic-') as t:
  root=Path(t);old,actual=project(base,root/'old',False);new,_=project(cand,root/'new',True,actual)
  stub=root/'stubs';classes=root/'classes';classes.mkdir()
  for n,s in STUBS.items():
   f=stub/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s)
  run('java','-Xmx200m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-d',classes,*stub.rglob('*.java'),HERE/'SelectionLogicParity.java')
  run('java','-Xmx260m','-Xverify:all','-cp',str(classes),'SelectionLogicParity',old,new)
  print('Exact real DEX selection logic oracle',sha(base),sha(cand),flush=True)
if __name__=='__main__':main()
