/** Prove the reviewed current ModernShorts method projection's typed lambdas. */
import java
from LambdaExpr expression, Location location, string path
where
  path = expression.getFile().getRelativePath() and
  path = "porting/source-ownership/fragments/batch11-modern/java/e/e/a/ModernShorts.java" and
  location = expression.getLocation()
select path, location.getStartLine(), location.getStartColumn(),
  location.getEndLine(), location.getEndColumn()
