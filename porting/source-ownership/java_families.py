"""Authoritative Java families that must reproduce the accepted runtime definitions.

An identity migration retains the exact parent DEX definition after compilation,
rather than emitting an unnecessary replacement. A future behavioral edit must
explicitly introduce a replacement contract, not change the accepted hash alone.
"""
import os
import re
from owner import checked_file, digest, need, read_json, smali_rel

class JavaFamilies:
    def __init__(self, root, manifest, *, parent, accepted, competing=()):
        self.root = root
        self.data = d = read_json(manifest)
        common={'schema','version','public_parent','accepted_candidate','sources',
                'definitions','program_classes','trace_only_classes','synthetic_aliases'}
        expected=common|({'historical_batches','historical_security_sources'} if d.get('schema')==1 else set())
        need(set(d) == expected and d['schema'] in (1,2) and d['public_parent'] == parent and d['accepted_candidate'] == accepted,
             'Java family baseline drift')
        self.sources = []
        self.names = set(d['sources'])
        need(self.names and all(re.fullmatch(r'[A-Za-z0-9_]+', n) for n in self.names), 'invalid Java family')
        for name, row in sorted(d['sources'].items()):
            need(set(row) == ({'source','historical_source'}|({'edits'} if d['schema']==2 else set())), 'invalid source owner row')
            source = checked_file(root,row['source'])
            prior = checked_file(root,row['historical_source'])
            need(source != prior and source.name == prior.name == name+'.java','invalid source path '+name)
            reviewed=prior.read_bytes()
            # The phase-4 identity migration incorporates reviewed, exact
            # downstream Smali edits in the original Java. Validate the
            # declared source edits as well as every emitted parent byte.
            for edit in row.get('edits',()):
                need(set(edit)=={'before','after'} and edit['before']!=edit['after'],
                     'invalid reviewed Java edit '+name)
                before,after=(edit[x].encode() for x in ('before','after'))
                need(before and reviewed.count(before)==1,'nonunique historical Java edit '+name)
                reviewed=reviewed.replace(before,after)
            need(source.read_bytes()==reviewed,'historical/current Java source drift '+name)
            self.sources.append(source)
        need(len(set(self.sources)) == len(self.names), 'duplicate program source')
        self.defs = d['definitions']
        need(not set(self.defs).intersection(competing), 'competing source owner')
        for typ, row in self.defs.items():
            smali_rel(typ)
            need(typ[1:-1].split('/')[-1].split('$')[0] in self.names and
                 set(row) == {'sha256','dex','mode','registration'} and
                 row['dex']=='helper' and row['mode']=='inherited-unchanged' and
                 row['registration']=={'jvm':'inherited','manager':'inherited'} and
                 bool(re.fullmatch('[0-9a-f]{64}',row['sha256'])), 'unreviewed Java definition '+typ)
        need({'Le/e/a/'+n+';' for n in self.names} <= self.defs.keys(), 'missing family owner')
        self.classes = set(d['program_classes'])
        need(len(self.classes)==len(d['program_classes']) and
             all(re.fullmatch(r'e/e/a/[A-Za-z0-9_$]+\.class', n) for n in self.classes) and
             {'L'+n[:-6]+';' for n in self.classes} <= self.defs.keys(), 'unreviewed program classes')
        self.trace_only=d['trace_only_classes']
        need(isinstance(self.trace_only,dict) and not set(self.trace_only)&self.classes and
             all(re.fullmatch(r'e/e/a/[A-Za-z0-9_]+\$[0-9]+\.class',n) and
                 n.split('/')[-1].split('$')[0] in self.names and
                 'L'+n[:-6]+';' not in self.defs and re.fullmatch('[0-9a-f]{64}',h)
                 for n,h in self.trace_only.items()),'unreviewed trace-only synthetic')
        aliases=d['synthetic_aliases']
        need(len(set(aliases.values()))==len(aliases) and
             set(aliases.values())==self.defs.keys()-{'L'+n[:-6]+';' for n in self.classes} and
             not set(aliases).intersection(self.defs), 'unexpected synthetic owner mapping')
        for src,dst in aliases.items():
            smali_rel(src);smali_rel(dst)
            need(src.rsplit('$',1)[0]==dst.rsplit('$',1)[0], 'synthetic family drift')
        self.aliases=aliases

    def compile(self, abi, cache, work, runner, *, javac=None, trace_abi=()):
        need(not trace_abi or javac is not None,'trace-only ABI forbidden for production')
        out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        runner(*prefix,'-g:none','-encoding','UTF-8','-proc:none','-cp',
               os.pathsep.join(map(str,(abi,*trace_abi,cache/'deps/api28.jar'))),'-d',out,*self.sources)
        self.verify_classes(out,trace=javac is not None)
        return out

    def verify_classes(self,out,*,trace=False):
        actual={f.relative_to(out).as_posix() for f in out.rglob('*.class')}
        expected=self.classes | (set(self.trace_only) if trace else set())
        need(actual==expected,'Java family class inventory or stub leak: missing='+
             str(sorted(expected-actual))+' unexpected='+str(sorted(actual-expected)))
        # javac target-8 creates a code-free synthetic private-constructor
        # marker. ECJ does not. Only this explicit, reviewed class is allowed
        # in source-trace output; the production JAR still has precisely 14.
        if trace:
            for name,h in self.trace_only.items():
                need(digest(out/name)==h,'trace-only synthetic definition drift '+name)

    def verify_generated(self, decoded, parent):
        files={f.relative_to(decoded).as_posix() for f in decoded.rglob('*.smali')}
        need(files=={smali_rel(t) for t in (self.defs.keys()-self.aliases.values())|self.aliases.keys()},
             'unexpected generated Java family inventory')
        # D8's whole-batch synthetic numbers differ from the inherited class
        # names. Only the reviewed mappings may be normalized; the full body
        # SHA after mapping must exactly match the actual parent definition.
        for f in sorted(decoded.rglob('*.smali')):
            s=f.read_text();new=s
            for a,b in self.aliases.items():new=new.replace(a,b)
            if new!=s:f.write_text(new)
        for a,b in self.aliases.items():
            src,dst=(decoded/smali_rel(t) for t in (a,b))
            need(not dst.exists(),'duplicate normalized synthetic')
            src.rename(dst)
        for typ,row in self.defs.items():
            p=parent/smali_rel(typ);g=decoded/smali_rel(typ)
            need(digest(p)==row['sha256']==digest(g) and p.read_bytes()==g.read_bytes(),
                 'Java family generated/parent definition or ABI drift '+typ)
        print('PASS authoritative Java family definitions',len(self.defs),flush=True)

    def verify_donors(self, donors):
        for typ in self.defs:
            need(not any((d/smali_rel(typ)).exists() for d in donors),
                 'competing Smali donor on Java family '+typ)

    def verify_final(self, final):
        for typ,row in self.defs.items():
            need(digest(final/smali_rel(typ))==row['sha256'],'final Java family drift '+typ)
        print('PASS final Java owner identity',len(self.defs),flush=True)

    def verify_historical_batches(self, extra_names):
        # Replaced cumulative traces must have precisely the known Java file
        # inventories; new unrelated source cannot silently disappear.
        expected={f'v2.7.1-dev.{i}' for i in range(1,8)}
        need(set(self.data['historical_batches'])==expected,'historical trace batch inventory')
        seen=set()
        for batch,names in self.data['historical_batches'].items():
            files=sorted(p.name for p in (self.root/'porting/revisions'/batch/'java').rglob('*.java'))
            need(files==names and len(files)==len(set(files)), 'historical Java trace drift '+batch)
            seen.update(files)
        need(seen=={n+'.java' for n in self.names}|set(extra_names),'uncovered historical Java source')
        historical=self.data['historical_security_sources']
        need(set(historical)=={'v2.6.5-dev.16','v2.6.5-dev.17','v2.6.8-dev.15'},
             'historical security trace scope drift')
        for batch,names in historical.items():
            actual={p.name for p in (self.root/'porting/revisions'/batch/'java').rglob('*.java')}
            expected=actual & seen
            need(set(names)==expected and len(names)==len(set(names)),
                 'historical security source inventory drift '+batch)
