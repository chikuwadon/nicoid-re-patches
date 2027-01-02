/** The selected nested current Java bodies, not their ABI-only enclosing shells. */
import java
from string path, string kind, string name, int arity, int line, int col
where
 (
  path = "porting/source-ownership/fragments/phase5-batch5-inline/java/e/e/a/VideoTabInlineController248.java"
  or path = "porting/source-ownership/fragments/phase5-batch6-inline/java/e/e/a/VideoTabInlineController248.java"
  or path = "porting/source-ownership/fragments/phase5-batch7-inline/java/e/e/a/VideoTabInlineController248.java"
  or (path = "porting/source-ownership/fragments/phase5-batch8-inline/java/e/e/a/VideoTabInlineController248.java" or path = "porting/source-ownership/fragments/phase5-batch9-inline/java/e/e/a/VideoTabInlineController248.java")
  or path = "extensions/extension/src/main/java/e/e/a/UiDialogs.java"
 ) and
 exists(Callable c |
   arity = c.getNumberOfParameters() and
   (c instanceof Constructor and name = "<init>" or not c instanceof Constructor and name = c.getName()) and
   (
     (kind = "body" and exists(Stmt s |
       s.getFile().getRelativePath() = path and s.getEnclosingCallable() = c and not s instanceof BlockStmt and
       line = s.getLocation().getStartLine() and col = s.getLocation().getStartColumn()
     ))
     or (kind = "empty" and c.getFile().getRelativePath() = path and
       line = c.getLocation().getStartLine() and col = c.getLocation().getStartColumn())
   )
 )
select path, kind, name, arity, line, col
