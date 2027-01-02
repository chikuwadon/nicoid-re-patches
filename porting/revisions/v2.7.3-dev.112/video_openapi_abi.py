"""Stable public openApi compile-only ABI proof; never a D8 program donor."""
import hashlib,re,zipfile
from pathlib import Path
TYPE='Lnicoid/network238/ReadOnlyConnection239;'
SIG='openApi(Ljava/net/URL;Ljava/lang/String;Ljava/lang/String;)Ljava/net/URLConnection;'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(Path(p).read_bytes())
def prepare(public_mpp,work,cache,stub,spec,runner,smali_cp):
    public_mpp=Path(public_mpp);work=Path(work);stub=Path(stub)
    need(digest(public_mpp)==spec['public_parent'] and public_mpp.stat().st_size==spec['public_bytes'],'exact public parent MPP stable source')
    lock=spec['network_abi'];need(digest(stub)==lock['stub_sha256'],'exact compile-only stub SHA')
    work.mkdir()
    with zipfile.ZipFile(public_mpp) as z:
        need(z.namelist().count('nicoid/helpers-stable.mpe')==1,'stable network member unique');raw=z.read('nicoid/helpers-stable.mpe')
    need(sha(raw)==lock['stable_sha256'],'real public stable DEX SHA');dex=work/'stable.dex';dex.write_bytes(raw)
    decoded=work/'decoded';runner('java','-Xmx220m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes',TYPE,dex,'-o',decoded)
    p=decoded/'nicoid/network238/ReadOnlyConnection239.smali';need({x.relative_to(decoded).as_posix() for x in decoded.rglob('*.smali')}=={'nicoid/network238/ReadOnlyConnection239.smali'} and digest(p)==lock['actual_class_sha256'],'exact stable actual class')
    matches=re.findall(r'(?ms)^\.method public static '+re.escape(SIG)+r'\n.*?^\.end method$',p.read_text())
    need(len(matches)==1 and sha(matches[0].encode())==lock['actual_method_sha256'] and p.read_text().startswith('.class public final '+TYPE+'\n') and 'Ljava/io/IOException;' in matches[0].split('.end annotation',1)[0],'real public openApi access/signature/throws')
    out=work/'program';out.mkdir();runner('java','-Xmx200m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-d',out,stub)
    need({x.relative_to(out).as_posix() for x in out.rglob('*.class')}=={'nicoid/network238/ReadOnlyConnection239.class'},'narrow compile-only ABI output')
    return out
