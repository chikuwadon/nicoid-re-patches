/** Exact alias callables, natural lambdas and original ABI forwarding calls in the verified trace source. */
import java
from Location location, string path, string kind, string name, string target, int arity
where
  path = "porting/revisions/v2.7.3-dev.109/trace-java/e/e/a/ModernShorts.java" and
  (
    exists(LambdaExpr expression |
      path = expression.getFile().getRelativePath() and
      kind = "lambda" and name = "" and target = "" and arity = -1 and
      location = expression.getLocation()
    ) or
    exists(Method m |
      path = m.getFile().getRelativePath() and
      m.getDeclaringType().getName() = "ModernShorts" and
      m.getName().matches("nicoidTraceComplete%") and
      kind = "callable" and name = m.getName() and target = "" and
      arity = m.getNumberOfParameters() and location = m.getLocation() and
      exists(Stmt bodyStatement |
        bodyStatement.getFile().getRelativePath() = path and
        bodyStatement.getEnclosingCallable() = m and not bodyStatement instanceof BlockStmt
      )
    ) or
    exists(MethodCall call |
      path = call.getFile().getRelativePath() and
      call.getEnclosingCallable().getDeclaringType().getName() = "ModernShorts" and
      call.getMethod().getDeclaringType().getName() = "ModernShorts" and
      call.getMethod().getName().matches("nicoidTraceComplete%") and
      kind = "edge" and name = call.getEnclosingCallable().getName() and
      target = call.getMethod().getName() and arity = call.getNumArgument() and
      location = call.getLocation()
    )
  )
select path, kind, name, target, arity, location.getStartLine(), location.getStartColumn(),
  location.getEndLine(), location.getEndColumn()
