#!/usr/bin/env python3
import importlib.util
from pathlib import Path
import unittest
p=Path(__file__).resolve().parents[1]/"v2.3.0-release/tools/ambient_pacing232.py"
spec=importlib.util.spec_from_file_location("ambient", p)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

FIXTURE=""".class final Le/e/a/AmbientLight$Layer;
.super Ljava/lang/Object;
.method public run()V
    .locals 3
    invoke-virtual {v0, v1}, Landroid/view/TextureView;->getBitmap(Landroid/graphics/Bitmap;)Landroid/graphics/Bitmap;
    move-result-object v1
    return-void
.end method
.method publish()V
    .locals 4
    invoke-virtual {v0, v1, v2, v3}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
    div-int/2addr v2, v3
    invoke-virtual {v0, v1, v2, v3}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
    return-void
.end method
"""
class Test(unittest.TestCase):
    def test_only_success_path(self):
        output=mod.transform(FIXTURE)
        self.assertIn("invoke-static {v0, v1}, "+mod.NAME+"->ambient232Read",output)
        self.assertIn("invoke-static {v0, v1, v2, v3}, "+mod.NAME+"->ambient232Schedule",output)
        self.assertEqual(output.count("invoke-virtual {v0, v1, v2, v3}, Landroid/os/Handler;->postDelayed"),1)
        self.assertEqual(output.count("move-result-object v1"),1)
        self.assertIn("sub-long/2addr v3, v0",output)
    def test_reject_missing_capture(self):
        with self.assertRaises(ValueError):
            mod.transform(FIXTURE.replace("getBitmap", "other"))
    def test_reject_unexpected_schedule(self):
        with self.assertRaises(ValueError):
            mod.transform(FIXTURE.replace("div-int/2addr","add-int/2addr"))
    def test_reject_repeat(self):
        with self.assertRaises(ValueError):
            mod.transform(mod.transform(FIXTURE))
if __name__=="__main__":
    unittest.main()
