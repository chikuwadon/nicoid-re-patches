/** Prove the exact existing Java source path contributed all adapter lambdas. */
import java

from LambdaExpr expression, Location location, string path
where
  path = expression.getFile().getRelativePath() and
  path = "extensions/extension/src/main/java/e/e/a/ModernShorts.java" and
  location = expression.getLocation()
select path, location.getStartLine(), location.getStartColumn(),
  location.getEndLine(), location.getEndColumn()
