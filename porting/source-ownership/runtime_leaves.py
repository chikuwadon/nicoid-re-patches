"""Explicit Java leaves behind exact existing ABI bridges; no other Smali edits."""
import re
import os
import shutil
import hashlib
from pathlib import Path
from owner import checked_file, digest, need, read_json, smali_rel

METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def method_map(text):
    result={}
    for block in METHOD.findall(text):
        sig=block.splitlines()[0].split()[-1]
        need(sig not in result,'duplicate method signature '+sig)
        result[sig]=block
    return result
def hashtext(text):return hashlib.sha256(text.encode()).hexdigest()

def exact_bridge_calls(owner,typ,sig,bridge):
    calls=re.findall(r'(?m)^    (invoke-[^\n]+)$',bridge)
    target=owner+'->'+sig
    if owner=='Le/e/a/ShortsMetadata281;' and typ=='Le/e/a/ShortsBrowser;' and sig=='date(Le/e/a/ModernShorts$Item;Lorg/json/JSONObject;Lorg/json/JSONObject;)V':
        return calls==[
            'invoke-static {p0, p1, p2}, Le/e/a/ShortsBrowser;->commentCount277(Le/e/a/ModernShorts$Item;Lorg/json/JSONObject;Lorg/json/JSONObject;)V',
            'invoke-static {p0, p1, p2}, '+target]
    if owner=='Le/e/a/CatalogData281;' and typ=='Le/e/a/CatalogReorder98;' and sig=='commitCatalog(Lorg/json/JSONArray;Lorg/json/JSONArray;Ljava/util/List;Ljava/util/List;Ljava/util/List;Ljava/util/List;Ljava/lang/String;Ljava/util/Map;)V':
        return calls==['invoke-static/range {p0 .. p7}, '+target]
    if owner=='Le/e/a/ModernShortsMenu280;' and sig=='addMenuRow(Ljava/util/ArrayList;ZLjava/lang/String;Ljava/lang/String;Landroid/content/Intent;I)V':
        return calls==['invoke-static/range {p0 .. p5}, '+target]
    if owner=='Le/e/a/ListLayout279;' and typ=='Le/e/a/ShortsBrowser$Card;' and sig=='onMeasure(II)V':
        # Previously approved Card measurement bridge has exactly this one
        # helper call and the original required superclass measurement call.
        # Do not permit extra invokes or a different target/arguments/order.
        return calls==[
            'invoke-static {p0, p1}, Le/e/a/ListLayout279;->cardHeightSpec(Landroid/widget/FrameLayout;I)I',
            'invoke-super {p0, p1, p2}, Landroid/widget/FrameLayout;->onMeasure(II)V']
    return len(calls)==1 and calls[0].startswith('invoke-static ') and owner+'->' in calls[0]

class RuntimeLeaves:
    def __init__(self,root,manifest,*,parent,accepted,competing=()):
        self.root=root
        d=self.data=read_json(manifest)
        fields={'schema','version','source','public_parent','accepted_candidate','owner',
                'generated_sha256','owners','methods','new_registration'}
        if d.get('schema')==2:fields.add('compile_only_abi')
        need(set(d)==fields and d['schema'] in (1,2) and
             d['public_parent']==parent and d['accepted_candidate']==accepted,
             'runtime leaf baseline drift')
        self.owner=d['owner'];smali_rel(self.owner)
        self.abi_types=set(d.get('compile_only_abi',[]))
        need(len(self.abi_types)==len(d.get('compile_only_abi',[])) and
             bool(self.abi_types)==(d['schema']==2) and self.owner not in self.abi_types and
             all(re.fullmatch(r'Le/e/a/[A-Za-z0-9_$]+;',t) for t in self.abi_types),'invalid leaf compile-only ABI declaration')
        self.source=checked_file(root,d['source'])
        need(self.source.name==Path(smali_rel(self.owner)).stem+'.java','runtime leaf source mismatch')
        self.additions={self.owner};self.replacements=set(d['owners'])
        need(d['new_registration']==[self.owner] and not self.additions&self.replacements and
             not (self.additions|self.replacements)&set(competing) and
             self.replacements==set(d['methods']),'competing runtime leaf owner')
        need(re.fullmatch('[0-9a-f]{64}',d['generated_sha256']) is not None,'invalid emitted leaf hash')
        for typ,rows in d['methods'].items():
            smali_rel(typ)
            need(rows and set(d['owners'][typ])=={'before','after'} and
                 all(re.fullmatch('[0-9a-f]{64}',h) for h in d['owners'][typ].values()),
                 'invalid leaf donor definition')
            for sig,r in rows.items():
                need(set(r)=={'before','after','bridge'} and
                    re.fullmatch('[0-9a-f]{64}',r['before']) and hashtext(r['bridge'])==r['after'] and
                    method_map(r['bridge'])=={sig:r['bridge']} and
                    exact_bridge_calls(self.owner,typ,sig,r['bridge']),
                    'invalid exact leaf bridge '+sig)

    def compile(self,cache,work,runner,*,javac=None,abi=None):
        out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        need(not self.abi_types or abi is not None,'missing pinned parent compile-only ABI')
        classpath=os.pathsep.join(map(str,((abi,) if self.abi_types else ())+(cache/'deps/api28.jar',)))
        runner(*prefix,'-g:none','-encoding','UTF-8','-proc:none','-cp',classpath,'-d',out,self.source)
        need({f.relative_to(out).as_posix() for f in out.rglob('*.class')}=={self.owner[1:-1]+'.class'},
             'runtime leaf program inventory')
        return out

    def transform(self,old,donor):
        # Existing class header, fields, method ABI, debug and all non-target
        # method bodies remain intact; the designated bridge is complete input.
        for typ,rows in self.data['methods'].items():
            path=old/smali_rel(typ)
            before=path.read_text();text=before
            need(digest(path)==self.data['owners'][typ]['before'],'leaf parent definition drift '+typ)
            original=method_map(before)
            for sig,r in rows.items():
                body=original[sig]
                need(hashtext(body)==r['before'] and body.splitlines()[0]==r['bridge'].splitlines()[0] and
                     text.count(body)==1,'leaf original ABI/method drift '+sig)
                text=text.replace(body,r['bridge'])
            need(hashtext(text)==self.data['owners'][typ]['after'],'unreviewed leaf owner bridge output')
            dst=donor/smali_rel(typ);need(not dst.exists(),'duplicate leaf donor '+typ)
            dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(text)

    def apply(self,roots,donor,cache,work,cp,prior,runner,*,abi=None):
        need(not any((r[0]/smali_rel(self.owner)).exists() for r in roots.values()),'leaf type already present')
        out=self.compile(cache,work,runner,abi=abi)
        jar=work/'program.jar';prior.engine.jar_folder(out,jar)
        d8=work/'d8';d8.mkdir()
        runner('java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26',
               '--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],
               *(('--classpath',abi) if self.abi_types else ()),'--output',d8,jar)
        decoded=work/'decoded'
        runner('java','-Xmx240m','-cp',cp,prior.BAK,'d','-a','26','-j','1',d8/'classes.dex','-o',decoded)
        need({f.relative_to(decoded).as_posix() for f in decoded.rglob('*.smali')}=={smali_rel(self.owner)},
             'leaf D8 inventory')
        generated=decoded/smali_rel(self.owner)
        need(digest(generated)==self.data['generated_sha256'],'leaf generated body drift')
        refs=set(re.findall(r'Le/e/a/[A-Za-z0-9_$]+;',generated.read_text()))-{self.owner}
        need(refs==self.abi_types,'unexpected runtime app reference or missing ABI type')
        dst=donor/smali_rel(self.owner);need(not dst.exists(),'duplicate generated leaf')
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(generated,dst)
        self.transform(roots['helper'][0],donor)
        count=sum(map(len,self.data['methods'].values()))
        print('PASS exact source-owned runtime leaves and', 'five' if count==5 else count, 'existing ABI bridges',flush=True)

    def verify_final(self,final):
        need(digest(final/smali_rel(self.owner))==self.data['generated_sha256'],'leaf final body drift')
        for typ,rows in self.data['methods'].items():
            path=final/smali_rel(typ)
            need(digest(path)==self.data['owners'][typ]['after'],'leaf final owner drift '+typ)
            actual=method_map(path.read_text())
            need(all(hashtext(actual[n])==r['after'] for n,r in rows.items()),'leaf final ABI bridge drift')
        print('PASS final runtime leaves and unchanged non-bridge definitions',flush=True)


class RuntimeLeafSequence:
    """Compose exact, disjoint method migrations without silently replacing an earlier owner's class."""
    def __init__(self, stages, *, competing=()):
        need(len(stages)>=2,'invalid leaf sequence')
        self.stages=tuple(stages)
        self.data=stages[-1].data
        self.additions=set();self.replacements=set();self.final={};seen={}
        for i,stage in enumerate(stages):
            need(stage.data['public_parent']==stages[0].data['public_parent'] and
                 not stage.additions&(self.additions|self.replacements|set(competing)) and
                 not stage.replacements&(self.additions|set(competing)),
                 'competing leaf sequence owner')
            self.additions|=stage.additions
            for typ,rows in stage.data['methods'].items():
                if typ in self.final:
                    need(stage.data['owners'][typ]['before']==self.final[typ] and
                         not set(rows)&seen[typ],'overlapping or unpinned leaf successor '+typ)
                seen.setdefault(typ,set()).update(rows)
                self.final[typ]=stage.data['owners'][typ]['after']
            self.replacements|=stage.replacements

    def apply(self,roots,donor,cache,work,cp,prior,runner,*,abi=None):
        original=roots['helper'][0]
        for i,stage in enumerate(self.stages):
            stage_work=work/str(i);stage_work.mkdir()
            # Stage input is a narrow view of the exact original or immediately
            # preceding donor. The intermediate whole-owner hash is checked
            # before editing any new method; no prior bridge can be overwritten.
            view=stage_work/'input';view.mkdir()
            for typ in stage.replacements:
                rel=smali_rel(typ);p=donor/rel
                if not p.exists():p=original/rel
                dst=view/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
            need(not any((r[0]/smali_rel(stage.owner)).exists() for r in roots.values()) and
                 not (donor/smali_rel(stage.owner)).exists(),'leaf sequence type already present')
            need(all(any((r[0]/smali_rel(t)).exists() for r in roots.values()) for t in stage.abi_types),
                 'leaf sequence compile-only ABI unavailable')
            sub=stage_work/'donor';sub.mkdir()
            stage_roots=dict(roots,helper=(view,roots['helper'][1]))
            stage.apply(stage_roots,sub,cache,stage_work,cp,prior,runner,abi=abi)
            for typ in stage.replacements|stage.additions:
                rel=smali_rel(typ);dst=donor/rel
                need(not dst.exists() or typ in stage.replacements and digest(dst)==stage.data['owners'][typ]['before'],
                     'leaf sequence donor drift '+typ)
                dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(sub/rel,dst)
        print('PASS exact disjoint runtime leaf succession',len(self.stages),'stages',flush=True)

    def verify_final(self,final):
        for stage in self.stages:
            need(digest(final/smali_rel(stage.owner))==stage.data['generated_sha256'],'inherited leaf final body drift')
            for typ,rows in stage.data['methods'].items():
                actual=method_map((final/smali_rel(typ)).read_text())
                need(all(hashtext(actual[n])==r['after'] for n,r in rows.items()),'inherited leaf bridge drift')
        for typ,h in self.final.items():
            need(digest(final/smali_rel(typ))==h,'leaf sequence final owner drift '+typ)
        print('PASS final inherited and successor leaf definitions',flush=True)
