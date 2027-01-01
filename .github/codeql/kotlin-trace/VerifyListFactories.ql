/** Prove actual extraction of the typed catalog/selection callback factory lambdas. */
import java

from LambdaExpr expression, Location location, string path
where
  path = expression.getFile().getRelativePath() and
  path = "porting/source-ownership/java/batch6/e/e/a/ListCallbackFactories.java" and
  location = expression.getLocation()
select path, location.getStartLine(), location.getStartColumn(),
  location.getEndLine(), location.getEndColumn()
