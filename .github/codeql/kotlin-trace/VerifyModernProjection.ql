/** Prove the current source's natural lambdas and the two actual trace-only ABI forwarding calls. */
import java
from Location location, string path, string kind
where
  path = "porting/revisions/v2.7.3-dev.108/trace-java/e/e/a/ModernShorts.java" and
  (
    exists(LambdaExpr expression |
      path = expression.getFile().getRelativePath() and
      kind = "lambda" and location = expression.getLocation()
    ) or
    exists(MethodCall call |
      path = call.getFile().getRelativePath() and
      call.getEnclosingCallable().getDeclaringType().getName() = "ModernShorts" and
      call.getEnclosingCallable().getName() = kind and
      (
        kind = "cookie" and call.getMethod().getName() = "nicoidTraceCurrentCookie" and call.getNumArgument() = 0 or
        kind = "addMenu" and call.getMethod().getName() = "nicoidTraceCurrentAddMenu" and call.getNumArgument() = 2
      ) and
      location = call.getLocation()
    )
  )
select path, kind, location.getStartLine(), location.getStartColumn(),
  location.getEndLine(), location.getEndColumn()
