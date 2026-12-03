#!/usr/bin/env python3
"""Offline regression tests for the narrow runtime overlay and CI routes."""
import unittest
from pathlib import Path
import overlay as o

ROOT=Path(__file__).resolve().parents[3]
FACTORY=Path(__file__).with_name("ripple233.smali").read_text(encoding="utf-8")
FIXTURE=(".class public final Le/e/a/UiDialogs;\n.super Ljava/lang/Object;\n\n"
         "# direct methods\n.method public static "+o.ACTION+"\n    .registers 19\n"
         "    invoke-static {v1}, Le/e/a/UiDialogs;->primaryAccent(Landroid/content/Context;)I\n"
         "    new-instance v11, Landroid/graphics/drawable/InsetDrawable;\n"
         "    new-instance v11, Landroid/graphics/drawable/ColorDrawable;\n"
         +o.ALLOC+"\n"+o.CTOR+"\n"+o.SET+"\n"
         "    invoke-static {v1}, Le/e/a/UiDialogs;->actionTextAccent(Landroid/content/Context;)I\n"
         "    return-void\n.end method\n\n.method private static untouched()V\n"
         "    .registers 0\n    return-void\n.end method\n")

class MotionTest(unittest.TestCase):
    def test_only_approved_action_and_factory(self):
        result=o.update_class(FIXTURE,FACTORY)
        o.verify_class(FIXTURE,result,FACTORY)
        self.assertIn(o.CALL,result)
        self.assertNotIn(o.CTOR,result)
        self.assertEqual(o.methods(FIXTURE)["untouched()V"],o.methods(result)["untouched()V"])
        self.assertEqual(set(o.methods(result))-set(o.methods(FIXTURE)),{o.FACTORY})
    def test_unexpected_constructor_rejected(self):
        with self.assertRaises(ValueError):
            o.update_class(FIXTURE.replace(o.CTOR,o.CTOR.replace("v9","v8")),FACTORY)
    def test_duplicate_constructor_rejected(self):
        with self.assertRaises(ValueError):
            o.update_class(FIXTURE.replace(o.CTOR,o.CTOR+"\n"+o.CTOR),FACTORY)
    def test_unrelated_change_rejected(self):
        result=o.update_class(FIXTURE,FACTORY).replace(".registers 0\n    return-void",".registers 1\n    return-void")
        with self.assertRaises(ValueError):o.verify_class(FIXTURE,result,FACTORY)
    def test_factory_policy(self):
        self.assertIn("DialogColors;->onAccent(I)I",FACTORY)
        self.assertIn("UiDialogs;->primaryAccent",FACTORY)
        self.assertIn("UiDialogs;->actionTextAccent",FACTORY)
        self.assertIn("PanelUi;->round",FACTORY)
        self.assertIn("const/high16 v2, 0x33000000",FACTORY)
        self.assertIn("ushr-int/lit8 v1, v1, 0x18",FACTORY)
        self.assertNotIn("Switch",FACTORY)
        self.assertNotIn("setOnTouchListener",FACTORY)
        self.assertNotIn("setStateListAnimator",FACTORY)
    def test_label_canonicalization(self):
        self.assertEqual(o.normalize_body(FACTORY),o.normalize_body(FACTORY.replace(":cond_secondary",":cond_0").replace(":cond_fallback",":cond_1").replace(":goto_color",":goto_0")))
    def test_routes(self):
        read=lambda p:(ROOT/p).read_text(encoding="utf-8")
        wf=read(".github/workflows/private-build.yml")
        self.assertIn("v2.3.3-dev.1",wf)
        self.assertIn("porting/revisions/v2.3.3-dev.1/build_candidate.sh",wf)
        self.assertIn("porting/revisions/v2.3.3-dev.1/build_candidate.sh",read("porting/revisions/v2.3.0-release/gradle/stage.sh"))
        self.assertIn("2[.]3[.]3-dev[.]1",read(".github/workflows/codeql-advanced.yml"))
        self.assertIn("version = 2.3.3-dev.1",read("gradle.properties"))

if __name__=="__main__":unittest.main()
