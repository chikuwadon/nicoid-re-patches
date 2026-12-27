"""Fail closed: current matrix only for a new app revision and version-only bump."""
import re
import subprocess
import sys

def git(*args):
    return subprocess.check_output(['git', *args], stderr=subprocess.DEVNULL)

def eligible(before, after, version):
    if not all(re.fullmatch('[0-9a-f]{40}', x) for x in (before, after)):
        return False
    if not re.fullmatch(r'2\.6\.5-dev\.[1-9][0-9]*',version):
        return False
    folder='porting/revisions/v'+version
    # The revision must be newly added, not a modification of a previously reviewed recipe.
    if git('ls-tree',before,'--',folder):
        return False
    paths=git('diff','--name-only','-z',before,after).decode().strip('\0').split('\0')
    if not any(p.startswith(folder+'/') for p in paths):
        return False
    if not all(p in ('AGENTS.md','gradle.properties') or p.startswith(folder+'/') or
               re.fullmatch(r'porting/quality-audit/[^/]+\.md',p) for p in paths):
        return False
    def props(sha):
        b=git('show',sha+':gradle.properties')
        return re.sub(rb'(?m)^version[ \t]*=[^\r\n]+$',b'version = <candidate>',b)
    if props(before)!=props(after):
        return False
    # Require canonical pin and exact recipe to be present in the checked-out candidate.
    return all(git('ls-tree',after,'--',folder+'/'+name) for name in ('candidate.json','reproduce.py'))

if __name__=='__main__':
    try:
        ok=eligible(*sys.argv[1:])
    except (ValueError, subprocess.SubprocessError, UnicodeError, TypeError):
        ok=False
    sys.exit(0 if ok else 1)
