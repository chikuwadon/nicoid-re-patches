/** Prove actual extraction of the nine naturally recompiled Shorts UI/order bindings. */
import java

from LambdaExpr expression, Location location, string path
where
  path = expression.getFile().getRelativePath() and
  path = "porting/source-ownership/fragments/batch8-cards/java/e/e/a/ShortsBrowser.java" and
  location = expression.getLocation()
select path, location.getStartLine(), location.getStartColumn(),
  location.getEndLine(), location.getEndColumn()
