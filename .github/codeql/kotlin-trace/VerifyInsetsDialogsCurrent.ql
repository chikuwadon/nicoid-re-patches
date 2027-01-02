/** Actual current selected inset and dialog callable body positions. */
import java
from string path, string name, int arity, Location location
where
  (
    path = "porting/source-ownership/fragments/phase5-batch5-insets/java/e/e/a/NormalVideoInsets.java" or
    path = "porting/source-ownership/fragments/phase5-batch5-dialogs/java/e/e/a/UiDialogs.java" or
    path = "porting/source-ownership/fragments/phase5-batch6-dialogs/java/e/e/a/UiDialogs.java" or
    path = "porting/source-ownership/fragments/phase5-batch6-dialogs/java/e/e/a/UiDialogs$0.java" or
    path = "porting/source-ownership/fragments/phase5-batch7-dialogs/java/e/e/a/UiDialogs.java" or
    (path = "porting/source-ownership/fragments/phase5-batch8-dialogs/java/e/e/a/UiDialogs.java" or path = "porting/source-ownership/fragments/phase5-batch9-dialogs/java/e/e/a/UiDialogs.java")
  ) and
  exists(Stmt statement, Callable c |
    statement.getFile().getRelativePath() = path and statement.getEnclosingCallable() = c and
    not statement instanceof BlockStmt and
    (c instanceof Constructor and name = "<init>" or not c instanceof Constructor and name = c.getName()) and
    arity = c.getNumberOfParameters() and location = statement.getLocation()
  )
select path, name, arity, location.getStartLine(), location.getStartColumn(), location.getEndLine(), location.getEndColumn()
