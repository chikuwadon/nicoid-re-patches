"""Generate only the one current approved ReadOnlyConnection239 API ABI.

The real stable DEX is separately SHA-pinned and disassembled. The Java stub
is compile-only, never a runtime donor, never included in a D8 program.
"""
import hashlib,zipfile,re
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def prepare_network_abi(public_mpp,work,cache,stub,lock,runner,smali_cp):
    public_mpp=Path(public_mpp);work=Path(work);cache=Path(cache);stub=Path(stub)
    p=lock['public_parent'];d=lock['network_abi']
    need(public_mpp.stat().st_size==p['bytes'] and digest(public_mpp)==p['sha256'],'exact public-parent network ABI input')
    need(digest(stub)==d['source_sha256'],'compile-only network ABI stub drift')
    work.mkdir()
    with zipfile.ZipFile(public_mpp) as z:
        need(z.namelist().count('nicoid/helpers-stable.mpe')==1,'stable DEX member collision')
        raw=z.read('nicoid/helpers-stable.mpe')
    need(hashlib.sha256(raw).hexdigest()==d['stable_dex_sha256'],'stable DEX hash drift')
    dex=work/'stable.dex';dex.write_bytes(raw)
    decoded=work/'decoded'
    typ,sig=d['descriptor'].split('->',1)
    need(typ=='Lnicoid/network238/ReadOnlyConnection239;' and sig=='openShortsGet(Ljava/net/URL;Ljava/lang/String;)Ljava/net/URLConnection;','network exact signature scope')
    runner('java','-Xmx240m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes',typ,dex,'-o',decoded)
    target=decoded/'nicoid/network238/ReadOnlyConnection239.smali'
    need({x.relative_to(decoded).as_posix() for x in decoded.rglob('*.smali')}=={'nicoid/network238/ReadOnlyConnection239.smali'},'network ABI disassembly exact type scope')
    need(digest(target)==d['actual_class_sha256'],'actual network boundary DEX drift')
    text=target.read_text()
    pattern=r'(?ms)^\.method public static '+re.escape(sig)+r'\n.*?^\.end method$'
    matches=re.findall(pattern,text);need(len(matches)==1 and text.startswith('.class public final '+typ+'\n') and
        '.annotation system Ldalvik/annotation/Throws;\n        value = {\n            Ljava/io/IOException;\n        }\n    .end annotation' in matches[0],'actual network ABI visibility/throws mismatch')
    out=work/'program';out.mkdir()
    runner('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-d',out,stub)
    need({x.relative_to(out).as_posix() for x in out.rglob('*.class')}=={'nicoid/network238/ReadOnlyConnection239.class'},'exact network ABI compiler fixture scope')
    print('PASS real stable network API descriptor and throws, one compile-only class, never shipped',flush=True)
    return out
