"""Deterministic reversible Java trace aliases for shared extractor identities.

Only an exact, manifest-reviewed method declaration name is changed. A
forwarding method with the original declaration and ordered arguments is
appended after the entire original class body, so all actual method bodies
and prior AST positions remain intact. This is a trace-only source, never
a runtime donor. Unreviewed syntax, aliases, and ambiguous anchors fail.
"""
import re

def need(ok,msg):
    if not ok:raise ValueError(msg)

def derive(raw:bytes,rows:list[dict])->bytes:
    text=raw.decode('utf-8');need(text.endswith('\n}\n') and '\r' not in text,'trace class closing anchor')
    revised=text;wrappers=[]
    names=set();aliases=set()
    for row in rows:
        need(set(row)=={'name','alias','declaration','arguments'},'trace alias contract')
        name,alias,decl,args=(row[k] for k in ('name','alias','declaration','arguments'))
        need(all(re.fullmatch(r'[A-Za-z_$][\w$]*',x) for x in (name,alias)) and name!=alias and name not in names and alias not in aliases,'trace alias naming scope')
        need(not re.search(r'\b'+re.escape(alias)+r'\b',text),'trace alias collides in source')
        mat=re.fullmatch(r'(\s*(?:public |private |protected )?static (?:[\w.$]+(?:\[\])*) )([\w$]+)\(([^()]*)\)\{',decl)
        need(mat and mat.group(2)==name and '\n' not in decl,'exact static Java declaration')
        params=mat.group(3)
        parts=[] if not params.strip() else params.split(',')
        # Unsupported generic commas/annotations/varargs require another
        # explicitly reviewed projection recipe, not a guessed argument list.
        need(all(re.fullmatch(r'\s*[\w.$]+(?:<\?>)?(?:\[\])*\s+[\w$]+\s*',x) for x in parts),'trace ABI parameter syntax')
        actual=[x.strip().split()[-1] for x in parts]
        need(args==actual and len(set(args))==len(args),'trace wrapper argument order')
        new=mat.group(1)+alias+'('+params+'){'
        need(revised.count(decl)==1 and revised.count(new)==0,'old declaration not unique')
        revised=revised.replace(decl,new,1)
        ret='' if mat.group(1).strip().endswith(' void') else 'return '
        wrappers.append(decl+ret+alias+'('+','.join(args)+');}')
        names.add(name);aliases.add(alias)
    need(names.isdisjoint(aliases),'trace name overlap')
    suffix='\n'.join(wrappers)+'\n'
    result=revised[:-2]+suffix+'}\n'
    # Prove whole source outside the two declaration names and suffix is
    # identical; this preserves actual bodies rather than trusting an alias.
    check=result[:-len(suffix+'}\n')]+'}\n'
    for row in reversed(rows):
        decl=row['declaration'];new=decl.replace(row['name']+'(',row['alias']+'(',1)
        need(check.count(new)==1,'trace alias reverse anchor');check=check.replace(new,decl,1)
    need(check.encode()==raw,'trace source inverse drift')
    return result.encode()
