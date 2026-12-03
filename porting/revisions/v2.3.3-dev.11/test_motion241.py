import unittest
from pathlib import Path
from hooks241 import *
HERE=Path(__file__).resolve().parent
JAVA=(HERE/"TabMotion241.java").read_text()
class MotionContract(unittest.TestCase):
    def test_bar(self):
        raw=".registers 17\n    move-object/from16 v0, p0\n    invoke-virtual/range {p0 .. p0}, "+HOST+"->removeBar()V\n    invoke-virtual {v8, v2}, Landroid/widget/HorizontalScrollView;->post(Ljava/lang/Runnable;)Z\n"
        out=bar(raw)
        self.assertEqual(out.count("->capture("),1)
        self.assertEqual(out.count("->schedule("),1)
        self.assertEqual(out.count("->removeBar()V"),1)
        self.assertEqual(out.count("->post("),1)
        with self.assertRaises(ValueError):bar(raw.replace("registers 17","registers 18"))
    def test_refresh(self):
        raw=".registers 7\n->anchor:Ljava/lang/String;\n->setSelectionFromTop(II)V\nLe/e/a/LocalReload244;->top\n    invoke-virtual {v1, v2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z"
        self.assertIn("->sameRefreshAnchor",refresh(raw))
        self.assertIn("->setSelectionFromTop(II)V",refresh(raw))
        self.assertIn("anchor!=null&&!anchor.isEmpty()&&anchor.equals(candidate)",JAVA)
    def test_cleanup(self):
        for text in ("onViewDetachedFromWindow(View v){finish();}","onScrollChanged(){finish();}","onAnimationEnd(Animator animation){finish();}","target.setAlpha(255)","bar.getOverlay().remove(floating)","removeOnPreDrawListener(this)","removeOnScrollChangedListener(this)","animator.removeAllUpdateListeners()"):
            self.assertIn(text,JAVA)
    def test_motion_bounds(self):
        for text in ("insideViewport(line,old)","insideViewport(line,next)","id(line).equals(snapshot[0])","ValueAnimator.areAnimatorsEnabled()","animator.setDuration(180)","root.setTag(SNAPSHOT,null)"):
            self.assertIn(text,JAVA)
        for forbidden in ("setOnClickListener","setOnTouchListener","setLayoutParams","setSelectionFromTop","setBackground("):
            self.assertNotIn(forbidden,JAVA)
if __name__=="__main__":unittest.main()
