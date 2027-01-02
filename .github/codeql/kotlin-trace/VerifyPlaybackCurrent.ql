/** Actual current Phase5 source statement, lambda and method-reference positions. */
import java
from string path, string kind, string name, int arity, Location location
where
  (path.matches("porting/source-ownership/fragments/phase5-batch3-playback/java/e/e/a/PopupReturnFactories.java") or path.matches("porting/source-ownership/fragments/phase5-batch7-playback/state/java/e/e/a/%.java") or (path.matches("porting/source-ownership/fragments/phase5-batch8-playback/state/java/e/e/a/%.java") or path.matches("porting/source-ownership/fragments/phase5-batch9-playback/state/java/e/e/a/%.java"))) and
  (
    exists(LambdaExpr expression |
      expression.getFile().getRelativePath() = path and kind = "lambda" and
      name = "" and arity = -1 and location = expression.getLocation()
    ) or
    exists(MemberRefExpr expression |
      expression.getFile().getRelativePath() = path and kind = "reference" and
      name = expression.getReferencedCallable().getName() and arity = expression.getReferencedCallable().getNumberOfParameters() and location = expression.getLocation()
    ) or
    exists(Stmt statement, Callable c |
      statement.getFile().getRelativePath() = path and statement.getEnclosingCallable() = c and not statement instanceof BlockStmt and
      (c instanceof Constructor and name = "<init>" or not c instanceof Constructor and name = c.getName()) and
      arity = c.getNumberOfParameters() and kind = "body" and location = statement.getLocation()
    )
  )
select path, kind, name, arity, location.getStartLine(), location.getStartColumn(), location.getEndLine(), location.getEndColumn()
