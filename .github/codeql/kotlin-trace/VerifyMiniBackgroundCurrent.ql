/** Explicit current Mini/Direct source body or declaration, plus real natural lambdas. */
import java
from string path, string kind, string name, int arity, Location loc
where
  path.matches("porting/source-ownership/fragments/phase5-batch4-playback/mini/java/e/e/a/%.java") and
  (
    exists(LambdaExpr e |
      e.getFile().getRelativePath() = path and kind = "lambda" and name = "" and arity = -1 and loc = e.getLocation()
    ) or
    exists(Stmt stmt, Callable c |
      stmt.getFile().getRelativePath() = path and stmt.getEnclosingCallable() = c and not stmt instanceof BlockStmt and
      (c instanceof Constructor and name = "<init>" or not c instanceof Constructor and name = c.getName()) and arity = c.getNumberOfParameters() and
      kind = "body" and loc = stmt.getLocation()
    ) or
    exists(Callable c |
      c.getFile().getRelativePath() = path and
      (c instanceof Constructor and name = "<init>" or not c instanceof Constructor and name = c.getName()) and arity = c.getNumberOfParameters() and
      kind = "declaration" and loc = c.getLocation()
    )
  )
select path, kind, name, arity, loc.getStartLine(), loc.getStartColumn(), loc.getEndLine(), loc.getEndColumn()
