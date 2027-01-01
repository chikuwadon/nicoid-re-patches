"""Only the explicitly verified parent constant changes compile-only output."""
import hashlib,struct,subprocess,sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[4]
EMITTER=ROOT/'porting/tools/helper_compile_stubs.py'
WRAPPER=ROOT/'porting/revisions/v2.6.5-dev.12/compile_abi.py'
OWNER='e/e/a/IconMotion265'
class Constants(unittest.TestCase):
    def test_reviewed_constant(self):
        with tempfile.TemporaryDirectory() as t:
            w=Path(t);root=w/'smali';p=root/(OWNER+'.smali');p.parent.mkdir(parents=True)
            p.write_text('.class public final L'+OWNER+';\n.super Ljava/lang/Object;\n.field public static final OVERFLOW:I = 0x23\n')
            def run(out,*extra):
                return subprocess.run([sys.executable,'-B',WRAPPER,EMITTER,root,out,*extra],capture_output=True)
            default=w/'old.jar';fixed=w/'new.jar'
            self.assertEqual(run(default).returncode,0)
            self.assertEqual(run(fixed,OWNER+':OVERFLOW:I=35').returncode,0)
            with ZipFile(default) as z:old=z.read(OWNER+'.class')
            with ZipFile(fixed) as z:new=z.read(OWNER+'.class')
            self.assertNotIn(b'ConstantValue',old)
            self.assertIn(b'ConstantValue',new);self.assertIn(b'\x03'+struct.pack('>i',35),new)
            self.assertNotEqual(run(w/'wrong.jar',OWNER+':OVERFLOW:I=36').returncode,0)
            self.assertNotEqual(run(w/'duplicate.jar',OWNER+':OVERFLOW:I=35',OWNER+':OVERFLOW:I=35').returncode,0)
if __name__=='__main__':unittest.main()
