#!/usr/bin/env python3
import importlib.util
import unittest
from pathlib import Path
p=Path(__file__).with_name("integrate_cast.py")
spec=importlib.util.spec_from_file_location("integrate_cast",p)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class Test(unittest.TestCase):
    def test_relocate_exact_names(self):
        a="Landroidx/core/Foo;"
        b="Lcom/google/android/gms/Test;"
        raw=".class public "+a+"\n.super Ljava/lang/Object;\n"
        other=".class public "+b+"\n.super "+a+'\n    const-string v0, "androidx.core.Foo"\n'
        out=m.move_donor({a:raw,b:other})
        self.assertIn(m.relocated(a),out)
        self.assertIn("app.nicoid.castvendor.androidx.core.Foo",out[b])
        self.assertIn(m.relocated(a),out[b])
    def test_abi_guard(self):
        old=".class public Lfoo/A;\n.super Ljava/lang/Object;\n.method public static f()V\n.end method\n"
        m.assert_abi(old,old,"Lfoo/A;")
        with self.assertRaisesRegex(ValueError,"ABI"):
            m.assert_abi(old,old.replace("public static","private static"),"Lfoo/A;")
    def test_reflection_names(self):
        n="Lapp/nicoid/castvendor/androidx/core/Foo;"
        lookup={"androidx.core.Foo":{n},"androidx/core/Foo":{n}}
        self.assertEqual(m.names_from_text("androidx.core.Foo",lookup),{n})
        self.assertEqual(m.names_from_text("Landroidx/core/Foo;",lookup),{n})
        self.assertFalse(m.names_from_text("androidx.core.FooBar",lookup))
    def test_member_resolution(self):
        raw=".super Ljava/lang/Object;\n.method public f()V\n.end method\n"
        x={"La;":m.abi(raw),"Lb;":m.abi(".super La;\n")}
        self.assertTrue(m.resolve(x,"Lb;","f()V"))
        self.assertFalse(m.resolve(x,"Lb;","g()V"))
if __name__=="__main__":
    unittest.main()
