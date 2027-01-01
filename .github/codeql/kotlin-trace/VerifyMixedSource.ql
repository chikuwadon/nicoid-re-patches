/** Prove the live callables, and distinguish retained older security-audit sources. */
import java

from Callable c, string p
where p = c.getFile().getRelativePath() and
  (
    c.getName() = "parse" and
    (p.matches("%/e/e/a/ShortsCard274.java") or p.matches("%/e/e/a/ShortsPostedTime272.kt")) or
    c.getName() = "commentRanges" and p.matches("%/e/e/a/CommentSearch268.java") or
    c.getName() = "searchIcon" and p.matches("%/e/e/a/AppBarMotion273.java") or
    c.getName() = "wrap" and p.matches("%/e/e/a/IconMotion265.java") or
    c.getName() = "bindImage" and p.matches("%/e/e/a/ControlChrome270.java") or
    c.getName() = "prepareQuery" and p.matches("%/e/e/a/ShortsChrome274.java") or
    c.getName() = "install" and p.matches("%/e/e/a/ShortsPlayer276.java")
  )
select p
