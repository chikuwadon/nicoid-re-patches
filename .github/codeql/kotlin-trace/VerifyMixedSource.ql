/** Verify the actual live Java/Kotlin parse methods, not just their source files. */
import java

from Callable c, string p
where c.getName() = "parse" and p = c.getFile().getRelativePath() and
  (p.matches("%/e/e/a/ShortsCard274.java") or
   p.matches("%/e/e/a/ShortsPostedTime272.kt"))
select p
