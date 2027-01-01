"""Explicit Java leaves behind exact existing ABI bridges; no other Smali edits."""
import re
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

class RuntimeLeaves:
    def __init__(self,root,manifest,*,parent,accepted,competing=()):
        self.root=root
        d=self.data=read_json(manifest)
        need(set(d)=={'schema','version','source','public_parent','accepted_candidate','owner',
                     'generated_sha256','owners','methods','new_registration'} and d['schema']==1 and
             d['public_parent']==parent and d['accepted_candidate']==accepted,
             'runtime leaf baseline drift')
        self.owner=d['owner'];smali_rel(self.owner)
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
                    r['bridge'].count('invoke-static ')==1 and self.owner+'->' in r['bridge'],
                    'invalid exact leaf bridge '+sig)

    def compile(self,cache,work,runner,*,javac=None):
        out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        runner(*prefix,'-g:none','-encoding','UTF-8','-proc:none','-cp',cache/'deps/api28.jar','-d',out,self.source)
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

    def apply(self,roots,donor,cache,work,cp,prior,runner):
        need(not any((r[0]/smali_rel(self.owner)).exists() for r in roots.values()),'leaf type already present')
        out=self.compile(cache,work,runner)
        jar=work/'program.jar';prior.engine.jar_folder(out,jar)
        d8=work/'d8';d8.mkdir()
        runner('java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26',
               '--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],
               '--output',d8,jar)
        decoded=work/'decoded'
        runner('java','-Xmx240m','-cp',cp,prior.BAK,'d','-a','26','-j','1',d8/'classes.dex','-o',decoded)
        need({f.relative_to(decoded).as_posix() for f in decoded.rglob('*.smali')}=={smali_rel(self.owner)},
             'leaf D8 inventory')
        generated=decoded/smali_rel(self.owner)
        need(digest(generated)==self.data['generated_sha256'],'leaf generated body drift')
        dst=donor/smali_rel(self.owner);need(not dst.exists(),'duplicate generated leaf')
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(generated,dst)
        self.transform(roots['helper'][0],donor)
        print('PASS exact source-owned runtime leaves and five existing ABI bridges',flush=True)

    def verify_final(self,final):
        need(digest(final/smali_rel(self.owner))==self.data['generated_sha256'],'leaf final body drift')
        for typ,rows in self.data['methods'].items():
            path=final/smali_rel(typ)
            need(digest(path)==self.data['owners'][typ]['after'],'leaf final owner drift '+typ)
            actual=method_map(path.read_text())
            need(all(hashtext(actual[n])==r['after'] for n,r in rows.items()),'leaf final ABI bridge drift')
        print('PASS final runtime leaves and unchanged non-bridge definitions',flush=True)
