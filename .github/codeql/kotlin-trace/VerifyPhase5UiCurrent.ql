/** Actual current Phase5 source statement, lambda and method-reference positions. */
import java
from string path, string kind, string name, int arity, Location location
where
  (
    path.matches("porting/source-ownership/fragments/phase5-batch2-ui/java/e/e/a/%.java") or
    path.matches("porting/source-ownership/fragments/phase5-batch4-ui/java/e/e/a/%.java") or
    path.matches("porting/source-ownership/fragments/phase5-batch4-nicolive/java/e/e/a/%.java") or
    path.matches("porting/source-ownership/fragments/phase5-batch4-playback/ui/java/e/e/a/%.java") or
    path.matches("porting/source-ownership/fragments/phase5-batch5-ui/java/e/e/a/%.java") or
    path.matches("porting/source-ownership/fragments/phase5-batch6-ui/java/e/e/a/%.java") or
    path.matches("porting/source-ownership/fragments/phase5-batch7-ui/java/e/e/a/%.java") or
    path.matches("porting/source-ownership/fragments/phase5-batch8-ui/java/e/e/a/%.java") or
    (path.matches("porting/source-ownership/fragments/phase5-batch8-playback/presentation/java/e/e/a/%.java") or path.matches("porting/source-ownership/fragments/phase5-batch9-playback/presentation/java/e/e/a/%.java")) or
    (path.matches("porting/source-ownership/fragments/phase5-batch8-playback/icons/java/e/e/a/%.java") or path.matches("porting/source-ownership/fragments/phase5-batch9-playback/icons/java/e/e/a/%.java")) or
    path = "porting/source-ownership/fragments/phase5-batch5-playback/presentation/java/e/e/a/PlaybackPresentation.java"
  ) and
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
