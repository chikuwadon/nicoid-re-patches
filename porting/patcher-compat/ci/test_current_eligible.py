import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from current_eligible import eligible

class ScopeTests(unittest.TestCase):
    def test_new_ui_candidate_only(self):
        old=os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                def git(*args):
                    return subprocess.check_output(['git',*args],stderr=subprocess.DEVNULL).decode().strip()
                def put(path,text):
                    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
                def commit():
                    git('add','.');git('commit','-m','fixture');return git('rev-parse','HEAD')
                git('init');git('config','user.name','Test');git('config','user.email','test@example.invalid')
                put('gradle.properties','version = 2.6.5-dev.11\nother = a\n')
                a=commit()
                rev='porting/revisions/v2.6.5-dev.12/'
                put(rev+'candidate.json','{}')
                put(rev+'reproduce.py','# fixture')
                put('gradle.properties','version = 2.6.5-dev.12\nother = a\n')
                b=commit()
                self.assertTrue(eligible(a,b,'2.6.5-dev.12'))
                self.assertFalse(eligible(b,b,'2.6.5-dev.12'))
                put('gradle.properties','version = 2.6.5-dev.12\nother = b\n')
                c=commit()
                self.assertFalse(eligible(a,c,'2.6.5-dev.12'))
                put('gradle.properties','version = 2.6.5-dev.12\nother = a\n')
                put('patches/src/main/x.kt','changed')
                d=commit()
                self.assertFalse(eligible(a,d,'2.6.5-dev.12'))
                self.assertFalse(eligible('bad',d,'2.6.5-dev.12'))
            finally:
                os.chdir(old)

if __name__=='__main__':unittest.main()
