import sys
from pathlib import Path
from typed_effects_current import engine
def owner_engine(rev):
    base=rev/'v2.7.3-dev.109/tests/verify_media.py'
    s=base.read_text()
    def one(a,b):
        nonlocal s
        if s.count(a)!=1:raise ValueError('strict interpreter anchor '+a)
        s=s.replace(a,b,1)
    # StringBuilder final class: append(String) returns this on normal
    # completion. No call is removed; both original and generated retains
    # exact effect and same exceptional handler.
    one("            if desc!='V':pending=v,desc","            if target=='Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;':v=vals[0]\n            if desc!='V':pending=v,desc")
    # Support reference arrays whose element itself is an array reference.
    one(r"(\[L[^;]+;)",r"(\[+L[^;]+;)")
    # Catch exact named types rather than treating all caught continuations
    # as Exception. A nested RuntimeException handler must genuinely execute.
    one("for kind in ('Ljava/lang/Exception;','Ljava/lang/Throwable;') if '*' in handlers else ('Ljava/lang/Exception;',):","for kind in tuple(dict.fromkeys(('Ljava/lang/Exception;','Ljava/lang/Throwable;') if '*' in handlers else handlers)):")
    class Source:
        def read_text(self):return s
        def __str__(self):return str(base)
    return engine(Source())
