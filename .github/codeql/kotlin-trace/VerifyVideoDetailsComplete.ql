/** Verify actual current VideoDetails source archive separately from inherited historical declarations. */
import java
from string path, string kind, string name, int arity, Location location
where
  path = "porting/source-ownership/fragments/phase5-batch3-video/java/e/e/a/VideoDetails.java" and
  (
    exists(LambdaExpr expression |
      expression.getFile().getRelativePath() = path and
      name = "" and arity = -1 and kind = "lambda" and location = expression.getLocation()
    ) or
    exists(Stmt statement, Callable callable |
      statement.getFile().getRelativePath() = path and
      statement.getEnclosingCallable() = callable and not statement instanceof BlockStmt and
      callable.getName() = name and callable.getNumberOfParameters() = arity and
      (name = "addLike" or
       name = "addMetadata" or
       name = "bind" or
       name = "bindChannel" or
       name = "bindOwner" or
       name = "button" or
       name = "buttons" or
       name = "capture" or
       name = "captureSeriesSource267" or
       name = "clearSessionDetails314" or
       name = "cookie" or
       name = "displaySeries267" or
       name = "dp" or
       name = "duration" or
       name = "fixedPath" or
       name = "followButton" or
       name = "initializeCookies" or
       name = "json" or
       name = "label" or
       name = "load" or
       name = "loadSeries" or
       name = "metadata" or
       name = "onDraw" or
       name = "onLayout" or
       name = "onMeasure" or
       name = "onViewAttachedToWindow" or
       name = "onViewDetachedFromWindow" or
       name = "open" or
       name = "queueMetadataCache265" or
       name = "refreshShortTags" or
       name = "rememberDetails" or
       name = "removeEldestEntry" or
       name = "renderDetails" or
       name = "renderSeries" or
       name = "request" or
       name = "scope" or
       name = "seriesHeader267" or
       name = "seriesVideos" or
       name = "shortDetails" or
       name = "shortStyle" or
       name = "state" or
       name = "syncDetailsEpoch314" or
       name = "target" or
       name = "text" or
       name = "thumbnail" or
       name = "tr" or
       name = "videoRow" or
       name = "watchData") and
      kind = "body" and location = statement.getLocation()
    ) or
    exists(Stmt statement, Constructor ctor |
      statement.getFile().getRelativePath() = path and
      statement.getEnclosingCallable() = ctor and not statement instanceof BlockStmt and
      name = "" and arity = ctor.getNumberOfParameters() and
      kind = "constructor" and location = statement.getLocation()
    )
  )
select path, kind, name, arity, location.getStartLine(), location.getStartColumn(),
  location.getEndLine(), location.getEndColumn()
