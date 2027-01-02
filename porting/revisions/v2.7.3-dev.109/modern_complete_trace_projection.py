"""Reversible CodeQL-only aliases for every explicit ModernShorts static method.

The original source remains the compiler/D8 proof owner. Only declaration
name tokens change; original ABI forwarding methods are appended. This
avoids extractor identity collisions with prior historical source without
changing any body or original call-site.
"""
import base64,hashlib,json,subprocess,re
from pathlib import Path
PREFIX='nicoidTraceComplete'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def ast(source,java='java',parser=None):
    parser=parser or Path(__file__).with_name('ModernCompleteAst.java')
    proc=subprocess.run([str(java),str(parser),str(source)],check=True,capture_output=True,text=True,encoding='utf-8')
    methods=[];lambdas=[];edges=[]
    for line in proc.stdout.splitlines():
        row=line.split('\t')
        if row[0]=='method':
            need(len(row)==14,'AST method row '+str(row[:2]))
            _,name,start,ns,ne,body,decl,args,void,arity,sl,sc,nl,nc=row
            methods.append({'name':name,'start':int(start),'name_start':int(ns),'name_end':int(ne),'body_start':int(body),'declaration':base64.b64decode(decl).decode(),'arguments':base64.b64decode(args).decode().split(',') if args else [],'void':void=='1','arity':int(arity),'declaration_position':[int(sl),int(sc)],'name_position':[int(nl),int(nc)]})
        elif row[0]=='lambda':
            need(len(row)==5,'AST lambda shape');lambdas.append([int(x) for x in row[1:]])
        elif row[0]=='edge':
            need(len(row)==8,'AST edge shape');edges.append({'caller':row[1],'target':row[2],'arity':int(row[3]),'position':[int(x) for x in row[4:]]})
        else:raise ValueError('unrecognized AST row')
    return methods,lambdas,edges
def index(raw,utf16):
    # Javac counts UTF-16; convert exactly for Python slicing, including non-BMP.
    need(utf16>=0,'negative source offset')
    total=0
    for i,c in enumerate(raw):
        if total==utf16:return i
        total+=2 if ord(c)>0xffff else 1
        need(total<=utf16,'offset splits surrogate pair')
    need(total==utf16,'offset past source');return len(raw)
def derive(raw,rows):
    source=raw.decode();need(source.endswith('\n}\n') and '\r' not in source and PREFIX not in source,'original exact source anchor')
    edits=[];wrappers=[];seen_names=set()
    for i,row in enumerate(rows):
        need(set(row)=={'name','alias','start','name_start','name_end','body_start','declaration','arguments','void','arity','declaration_position','name_position'},'reviewed AST row fields')
        name=row['name'];ident=PREFIX+f'{i:03d}_'+name;need(row['alias']==ident,'manifest alias naming drift')
        need(re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*',name) and ident not in seen_names,'alias name')
        seen_names.add(ident)
        s,ns,ne,o=[index(source,row[k]) for k in ('start','name_start','name_end','body_start')]
        need(s<=ns<ne<o and source[ns:ne]==name and source[s:o+1]==row['declaration'] and source[o]=='{','exact AST declaration source')
        args=row['arguments'];need(len(args)==row['arity'] and len(set(args))==len(args) and all(re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*',x) for x in args),'argument source and order')
        edits.append((ns,ne,ident,name))
        ret='' if row['void'] else 'return '
        wrappers.append('    '+source[s:o+1]+ret+ident+'('+','.join(args)+');}')
    need(edits and all(edits[i][1]<edits[i+1][0] for i in range(len(edits)-1)),'overlapping declaration edits')
    revised=source
    for ns,ne,ident,name in reversed(edits):revised=revised[:ns]+ident+revised[ne:]
    suffix='\n'.join(wrappers)+'\n'
    result=revised[:-2]+suffix+'}\n'
    # Reconstruct original bytes exactly, using alias token occurrence in the
    # renamed prefix only. No method body rewrite is permitted.
    reverse=result[:-len(suffix+'}\n')]+'}\n'
    for _,_,alias,name in reversed(edits):
        need(reverse.count(alias)==1,'reverse alias ambiguity')
        reverse=reverse.replace(alias,name,1)
    need(reverse.encode()==raw,'whole original source reverse drift')
    return result.encode()
def contract(original,manifest,java='java',parser=None,check_ast=True):
    spec=json.loads(Path(manifest).read_text())
    need(set(spec)=={'schema','original_source','original_sha256','source','sha256','classes','aliases','lambda_positions','lambda_spans','callables','edges','parser_sha256'},'projection manifest fields')
    parser=parser or Path(__file__).with_name('ModernCompleteAst.java')
    need(sha(Path(parser).read_bytes())==spec['parser_sha256'],'exact AST parser hash')
    raw=Path(original).read_bytes();need(spec['schema']==1 and sha(raw)==spec['original_sha256'],'original combined source SHA')
    if check_ast:
        rows,_,edges=ast(original,java,parser);need(rows==[{k:v for k,v in r.items() if k!='alias'} for r in spec['aliases']] and not edges,'original actual AST declaration inventory')
    derived=derive(raw,spec['aliases']);need(sha(derived)==spec['sha256'],'derived source SHA')
    return spec,derived
def validate_ast(source,spec,java='java',parser=None):
    rows,lambdas,edges=ast(source,java,parser)
    alias_rows=[r for r in rows if r['name'].startswith(PREFIX)]
    originals=[r for r in rows if not r['name'].startswith(PREFIX)]
    callables=[{'name':r['name'],'arity':r['arity'],'declaration_position':r['declaration_position'],'name_position':r['name_position']} for r in alias_rows]
    need(len(alias_rows)==len(originals)==len(spec['aliases']),'one original wrapper and one alias per actual static declaration')
    need(callables==spec['callables'] and lambdas==spec['lambda_spans'] and [v[:2] for v in lambdas]==spec['lambda_positions'] and edges==spec['edges'],'derived actual AST inventory')
    need(len(lambdas)==35 and len(set(tuple(x) for x in lambdas))==35 and len(edges)==len(alias_rows),'exact distinct lambda/forwarder scope')
    expected=[(m['name'],PREFIX+f'{i:03d}_'+m['name'],m['arity']) for i,m in enumerate(spec['aliases'])]
    need([(e['caller'],e['target'],e['arity']) for e in edges]==expected,'forwarder actual caller/target order')
    return True
