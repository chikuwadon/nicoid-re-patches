/** Complete current comment source actual extraction, including the natural settings listener. */
import java
from string path, string kind, string owner, string name, int arity, int line, int col
where
  (
    path = "porting/source-ownership/fragments/phase5-comments/java/e/e/a/CommentMotion.java" or
    path = "porting/source-ownership/fragments/phase5-comments/java/e/e/a/CommentMotionRules.java" or
    path.matches("porting/source-ownership/fragments/phase5-comments-current/java/e/e/a/%.java")
  ) and
  (
    exists(Callable c |
      (
        c.getFile().getRelativePath() = path or
        exists(Stmt bodyStatement |
          bodyStatement.getFile().getRelativePath() = path and
          bodyStatement.getEnclosingCallable() = c and not bodyStatement instanceof BlockStmt
        ) or
        c instanceof Constructor and c.getDeclaringType().getFile().getRelativePath() = path
      ) and
      owner = c.getDeclaringType().getName() and arity = c.getNumberOfParameters() and
      (c instanceof Constructor and name = "<init>" or not c instanceof Constructor and name = c.getName()) and
      kind = "callable" and line = 0 and col = 0
    ) or
    exists(LambdaExpr expr |
      path = "porting/source-ownership/fragments/phase5-comments-current/java/e/e/a/CommentStyle.java" and
      expr.getFile().getRelativePath() = path and kind = "lambda" and
      owner = "" and name = "" and arity = -1 and
      line = expr.getLocation().getStartLine() and col = expr.getLocation().getStartColumn()
    )
  )
select path, kind, owner, name, arity, line, col
