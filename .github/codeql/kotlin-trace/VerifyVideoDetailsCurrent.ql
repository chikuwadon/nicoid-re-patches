/** Verify actual current VideoDetails source archive separately from inherited historical declarations. */
import java
from string path, string kind, string name, int arity, Location location
where
  path = "porting/source-ownership/fragments/phase5-batch1-video/java/e/e/a/VideoDetails.java" and
  (
    exists(LambdaExpr expression |
      expression.getFile().getRelativePath() = path and
      name = "" and arity = -1 and kind = "lambda" and location = expression.getLocation()
    ) or
    exists(Stmt statement, Callable callable |
      statement.getFile().getRelativePath() = path and
      statement.getEnclosingCallable() = callable and not statement instanceof BlockStmt and
      callable.getName() = name and callable.getNumberOfParameters() = arity and
      (name = "removeEldestEntry" or name = "state" or name = "fixedPath" or name = "onDraw" or
       name = "onMeasure" or name = "onLayout" or name = "onViewAttachedToWindow" or name = "onViewDetachedFromWindow" or
       name = "shortStyle" or name = "dp" or name = "followButton" or name = "request" or name = "scope" or
       name = "target" or name = "text" or name = "thumbnail" or name = "videoRow" or name = "watchData" or name = "tr") and
      kind = "body" and location = statement.getLocation()
    )
  )
select path, kind, name, arity, location.getStartLine(), location.getStartColumn(),
  location.getEndLine(), location.getEndColumn()
