"""Reviewed role/receiver mappings for the new catalog/selection factory."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
from owner import need
from shorts_factory_binding import bind,ClassFile

FACTORY='e/e/a/ListCallbackFactories'
CATALOG='e/e/a/CatalogReorder98'
SELECT='e/e/a/SelectionD4'
ALIASES={name:(CATALOG,method+'$e-e-a-CatalogReorder98') for name,method in (
    ('saveResultTarget','lambda$save$14'),('sortViewsTarget','lambda$applySort$2'),
    ('startDragTarget','lambda$enter$3'),('dragToRowTarget','lambda$enter$4'),
    ('dragToUnfiledTarget','lambda$installUnfiled$5'),('selectionChangedTarget','lambda$toggleSelection$6'),
    ('selectAllTarget','lambda$toggleSelection$8'),('clearSelectionTarget','lambda$toggleSelection$9'),
    ('moveSelectionTarget','lambda$toggleSelection$10'),('finishSelectionTarget','lambda$toggleSelection$11'),
    ('editOrSaveTarget','lambda$new$1'))}
STATIC={
    'selectionButton':(CATALOG,'lambda$addSelectionButton$12'),
    'confirmExit':(CATALOG,'lambda$back$0'),
    'toggleCheckbox':(CATALOG,'lambda$toggleSelection$7'),
    'commitCatalog':(CATALOG,'lambda$save$13'),
    'chooseBulkAction':(SELECT,'lambda$1'),
    'pageSelectionFirst':(SELECT,'lambda$2'),
    'pageSelectionSecond':(SELECT,'lambda$3'),
    'pageSelectionAction':(SELECT,'lambda$4'),
    'finishBulkSelection':(SELECT,'lambda$0'),
    'firstViewAction':(SELECT,'lambda$5'),
    'secondViewAction':(SELECT,'lambda$6'),
    'thirdViewAction':(SELECT,'lambda$7'),
    'headerFirst':(SELECT+'$Header','lambda$1'),
    'headerSecond':(SELECT+'$Header','lambda$0'),
}
ROLES={name:name+'Target' for name in (
    'saveResult','sortViews','startDrag','dragToRow','dragToUnfiled','selectionChanged',
    'selectAll','clearSelection','moveSelection','finishSelection','editOrSave')}|{role:name for role,(_,name) in STATIC.items()}

def bind_list(data):
    return bind(data,factory=FACTORY,roles=ROLES,aliases=ALIASES,static_owners={role:owner for role,(owner,_) in STATIC.items()})

# The general compiler-only ABI stubs contain dummy Code in interface methods.
# Restore just this real inherited SAM's abstract declaration for this proof.
# The real parent/final interface DEX is validated by the proof owner; this
# derivative compiler ABI and factory classes are never packaged.
SAM='e/e/a/PlaylistStorage$Edit.class'
SUB='e/e/a/LocalPlaylists$Edit.class'
ORIGINAL='d8e127c0b6f69f3faf199bab240187c08c0ec7c930e71e5f8bbe87b063b47d80'
SUB_SHA='b856a6283c0058ab3c2f26fc032b67f5264b3ecad197ad8f46dc286de2cf2f6f'

def corrected_sam(data,sub):
    need(hashlib.sha256(data).hexdigest()==ORIGINAL and hashlib.sha256(sub).hexdigest()==SUB_SHA,
         'compiler-only inherited SAM ABI drift')
    c=ClassFile(data,factory=SAM[:-6]);s=ClassFile(sub,factory=SUB[:-6])
    need(c.methods=={('apply','(Le/e/a/LocalPlaylistData;)V'):(1,{'Code':bytes.fromhex('000200ff00000001b100000000')})} and not s.methods,
         'unexpected inherited SAM placeholder')
    # Only the compiler stub method declaration changes: ACC_PUBLIC|ABSTRACT,
    # no Code attribute. Keep the exact original CP and all class attributes.
    old=bytes.fromhex('060000020004000000000001000100060007000100050000000d000200ff00000001b1000000000001000b0000000a000100020009000a0609')
    new=bytes.fromhex('06000002000400000000000104010006000700000001000b0000000a000100020009000a0609')
    need(c.tail==old,'unexpected compiler-only SAM layout')
    out=data[:c.end]+new
    need(ClassFile(out,factory=SAM[:-6]).methods=={('apply','(Le/e/a/LocalPlaylistData;)V'):(0x0401,{})},
         'invalid abstract SAM compiler view')
    return out

def compiler_abi(abi,work):
    output=work/'list-compiler-only.jar'
    with ZipFile(abi) as source, ZipFile(output,'x') as dest:
        entries=source.namelist();need(len(entries)==len(set(entries)) and SAM in entries and SUB in entries,'missing/ambiguous SAM compile ABI')
        patched=corrected_sam(source.read(SAM),source.read(SUB))
        for entry in source.infolist():
            dest.writestr(entry,patched if entry.filename==SAM else source.read(entry))
    return output
