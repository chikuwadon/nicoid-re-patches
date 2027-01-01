/** Prove actual extraction of the typed ShortsBrowser callback factory lambdas. */
import java

from LambdaExpr expression, Location location, string path
where
  path = expression.getFile().getRelativePath() and
  path = "porting/source-ownership/java/batch5/e/e/a/ShortsCallbackFactories.java" and
  location = expression.getLocation()
select path, location.getStartLine(), location.getStartColumn(),
  location.getEndLine(), location.getEndColumn()
