/** Actual current phase5 data, queue, icon and inset source proof. */
import java
from string path, string kind, string owner, string name, int arity, int line, int col
where
  (
    path = "porting/revisions/v2.6.5-dev.12/java/e/e/a/SessionOrder265.java" or
    path = "extensions/extension/src/main/java/e/e/a/PlayerIcons.java" or
    path = "porting/revisions/v2.0.0-dev.1/java/e/e/a/NormalVideoInsets.java" or
    path.matches("porting/source-ownership/fragments/phase5-batch1-data/java/e/e/a/%.java") or
    path = "porting/source-ownership/fragments/phase5-batch2-ui/java/e/e/a/QueueSession265.java" or
    path = "porting/source-ownership/fragments/phase5-batch2-ui/java/e/e/a/PlaybackPresentation.java" or
    path = "porting/source-ownership/fragments/phase5-batch3-playback/java/e/e/a/PlaybackTransfer221.java" or
    path = "porting/source-ownership/fragments/phase5-batch3-playback/java/e/e/a/PopupReturn244.java" or
    path = "porting/source-ownership/fragments/phase5-batch4-playback/state/java/e/e/a/PopupReturn244.java" or
    path = "porting/source-ownership/fragments/phase5-batch4-playback/ui/java/e/e/a/PlaybackPresentation.java" or
    path = "porting/source-ownership/fragments/phase5-batch5-playback/presentation/java/e/e/a/PlaybackPresentation.java" or
    path = "porting/source-ownership/fragments/phase5-batch5-insets/java/e/e/a/NormalVideoInsets.java" or
    path = "porting/source-ownership/fragments/phase5-batch5-inline/java/e/e/a/VideoTabInlineController248.java" or
    path = "porting/source-ownership/fragments/phase5-batch6-inline/java/e/e/a/VideoTabInlineController248.java" or
    path = "porting/source-ownership/fragments/phase5-batch7-inline/java/e/e/a/VideoTabInlineController248.java" or
    path.matches("porting/source-ownership/fragments/phase5-batch7-playback/state/java/e/e/a/%.java") or
    (path.matches("porting/source-ownership/fragments/phase5-batch8-playback/state/java/e/e/a/%.java") or path.matches("porting/source-ownership/fragments/phase5-batch9-playback/state/java/e/e/a/%.java")) or
    (path = "porting/source-ownership/fragments/phase5-batch8-inline/java/e/e/a/VideoTabInlineController248.java" or path = "porting/source-ownership/fragments/phase5-batch9-inline/java/e/e/a/VideoTabInlineController248.java") or
    (path = "porting/source-ownership/fragments/phase5-batch8-playback/presentation/java/e/e/a/PlaybackPresentation.java" or path = "porting/source-ownership/fragments/phase5-batch9-playback/presentation/java/e/e/a/PlaybackPresentation.java")
  ) and
  (
    exists(Callable c |
      (c.getFile().getRelativePath() = path or
       exists(Stmt bodyStatement |
         bodyStatement.getFile().getRelativePath() = path and
         bodyStatement.getEnclosingCallable() = c and
         not bodyStatement instanceof BlockStmt
       )) and
      owner = c.getDeclaringType().getName() and arity = c.getNumberOfParameters() and
      (c instanceof Constructor and name = "<init>" or not c instanceof Constructor and name = c.getName()) and
      kind = "callable" and line = 0 and col = 0
    ) or
    exists(LambdaExpr expression |
      path = "extensions/extension/src/main/java/e/e/a/PlayerIcons.java" and
      expression.getFile().getRelativePath() = path and kind = "lambda" and
      owner = "" and name = "" and arity = -1 and
      line = expression.getLocation().getStartLine() and col = expression.getLocation().getStartColumn()
    )
  )
select path, kind, owner, name, arity, line, col
