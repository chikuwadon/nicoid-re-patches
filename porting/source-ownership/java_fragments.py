"""Java fragments for existing nested data types, never their enclosing shells."""
import os,re,importlib.util
from owner import checked_file,digest,need,read_json,smali_rel

class JavaFragments:
    def __init__(self,root,manifest,*,parent,accepted,competing=()):
        self.root=root; self.data=d=read_json(manifest)
        fields={'schema','version','public_parent','accepted_candidate','sources','shell_classes','definitions'}
        if d.get('schema')==2:fields|={'adapter_proof','extra_shell_classes'}
        need(set(d)==fields and d['schema'] in (1,2) and d['public_parent']==parent and d['accepted_candidate']==accepted,'fragment baseline drift')
        self.proof=None
        if d['schema']==2:
            path=checked_file(root,d['adapter_proof'])
            spec=importlib.util.spec_from_file_location('exact_fragment_trace',path)
            self.proof=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.proof)
        self.names=set(d['sources'])
        self.sources=[checked_file(root,row) for _,row in sorted(d['sources'].items())]
        need(self.names and {p.stem for p in self.sources}==self.names and
             all(re.fullmatch('[A-Za-z0-9_]+',n) for n in self.names),'invalid fragment sources')
        self.shells=set(d['shell_classes'])
        extra=set(d.get('extra_shell_classes',[]))
        need(len(extra)==len(d.get('extra_shell_classes',[])) and
             (not extra or ('ShortsBrowser' in self.names and extra=={'e/e/a/ShortsBrowser$Card.class','e/e/a/ShortsBrowser$OrderRow.class'})),
             'unreviewed compile-only nested shell scope')
        need(len(self.shells)==len(d['shell_classes']) and
             self.shells=={'e/e/a/'+n+'.class' for n in self.names}|extra,'invalid compile-only enclosing shell inventory')
        self.defs=d['definitions'];self.compiled_abi=()
        need(not set(self.defs)&set(competing) and self.defs,'competing fragment owner')
        for typ,row in self.defs.items():
            smali_rel(typ)
            name=typ[1:-1].split('/')[-1]
            keys={'sha256','generated_sha256','synthetic_constructor','dex','registration'}
            if row.get('comparison')=='adapter-trace':
                need(self.proof is not None and typ in self.proof.SCOPE and not row['synthetic_constructor'],'unreviewed adapter trace')
                keys.add('comparison')
            need('$' in name and name.split('$')[0] in self.names and
                 set(row)==keys and
                 row['dex']=='helper' and row['registration'] in ('inherited-present','inherited-absent') and
                 all(re.fullmatch('[0-9a-f]{64}',row[x]) for x in ('sha256','generated_sha256')) and
                 (not row['synthetic_constructor'] or
                  typ in {'Le/e/a/ModernShorts$Feed;','Le/e/a/ModernShorts$Home;','Le/e/a/ModernShorts$State;'} and
                  row['synthetic_constructor']=='('+typ+')V'),
                 'invalid fragment definition '+typ)
        self.classes={smali_rel(n).removesuffix('.smali')+'.class' for n in self.defs}
        need(not self.classes&self.shells,'compile-only shell leaked into program')

    def compile(self,abi,cache,work,runner,*,javac=None,trace_abi=(),omit_owners=()):
        need(not trace_abi,'unexpected fragment trace ABI')
        omit=set(omit_owners)
        need(not omit or javac is not None and omit in ({'SelectionD4'},{'SelectionD4','CatalogReorder98','PlaylistCatalogD2'}) and self.names=={'CatalogReorder98','ModernShorts','PlaylistCatalogD2','SelectionD4'},'unreviewed trace-only fragment exclusion')
        sources=[p for p in self.sources if p.stem not in omit]
        classes={p for p in self.classes if p.split('/')[-1].split('$')[0] not in omit}
        shells={p for p in self.shells if p.split('/')[-1].split('$')[0].split('.')[0] not in omit}
        selection={'e/e/a/SelectionD4$Anchor.class','e/e/a/SelectionD4$Mark.class','e/e/a/SelectionD4$State30.class'}
        catalog={'e/e/a/CatalogReorder98$'+n+'.class' for n in ('1','Item')}|{'e/e/a/PlaylistCatalogD2$'+n+'.class' for n in ('1','2','3','4','Entry','Cover','Labels','Tail','Tools')}
        removed=selection|(catalog if len(omit)==3 else set())
        need(not omit or self.classes-classes==removed and self.shells-shells=={'e/e/a/'+n+'.class' for n in omit},'excluded trace class inventory')
        out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        runner(*prefix,'-g:lines,source','-encoding','UTF-8','-proc:none','-cp',
               os.pathsep.join(map(str,(abi,cache/'deps/api28.jar'))),'-d',out,*sources)
        actual={f.relative_to(out).as_posix() for f in out.rglob('*.class')}
        need(actual==classes|shells,'fragment class or shell inventory drift')
        for n in shells:(out/n).unlink()
        need({f.relative_to(out).as_posix() for f in out.rglob('*.class')}==classes,'shell removal drift')
        return out

    @staticmethod
    def non_debug(text):
        # Ignore only line table entries and empty lines, not instructions,
        # class/member ABI, source name, labels, annotations or comments.
        return [line for line in text.splitlines() if line.strip() and not re.fullmatch(r'\s*\.line \d+',line)]

    def verify_generated(self,decoded,parent,**_):
        need({f.relative_to(decoded).as_posix() for f in decoded.rglob('*.smali')}==
             {smali_rel(t) for t in self.defs},'fragment D8 program scope drift')
        for typ,row in self.defs.items():
            g=decoded/smali_rel(typ);p=parent/smali_rel(typ)
            need(digest(g)==row['generated_sha256'] and digest(p)==row['sha256'],'fragment generated or accepted hash drift '+typ)
            if row.get('comparison')=='adapter-trace':
                self.proof.verify(g,p,typ);continue
            text=g.read_text()
            if row['synthetic_constructor']:
                # ECJ intentionally sees a normal explicit delegating ctor;
                # preserve the existing binary-only synthetic access flag.
                signature=row['synthetic_constructor']
                old='.method constructor <init>'+signature
                need(text.count(old+'\n')==1,'fragment synthetic constructor flag drift')
                text=text.replace(old+'\n','.method synthetic constructor <init>'+signature+'\n')
            need(self.non_debug(text)==self.non_debug(p.read_text()),'fragment opcode/ABI/annotation drift '+typ)
        print('PASS existing nested Java fragment definitions',len(self.defs),'(exact non-debug body and ABI; preserved line tables)',flush=True)

    def verify_donors(self,donors):
        need(not any((d/smali_rel(t)).exists() for d in donors for t in self.defs),'competing fragment donor')

    def verify_final(self,final):
        for typ,row in self.defs.items():need(digest(final/smali_rel(typ))==row['sha256'],'final fragment drift '+typ)
        print('PASS final Java fragment identity',len(self.defs),flush=True)
