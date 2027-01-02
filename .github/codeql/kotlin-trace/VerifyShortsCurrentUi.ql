/** Prove actual extraction of the naturally recompiled Shorts UI/order bindings. */
import java

from LambdaExpr expression, Location location, string path
where
  path = expression.getFile().getRelativePath() and
  (path = "porting/revisions/v2.7.3-dev.105/trace-java/e/e/a/ShortsBrowser.java" or path = "porting/revisions/v2.7.3-dev.106/trace-java/e/e/a/ShortsBrowser.java" or path = "porting/revisions/v2.7.3-dev.107/trace-java/e/e/a/ShortsBrowser.java") and
  location = expression.getLocation()
select path, location.getStartLine(), location.getStartColumn(),
  location.getEndLine(), location.getEndColumn()
