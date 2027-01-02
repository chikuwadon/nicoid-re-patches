/** Actual Phase5 current comment sources, not proof-only DEX program output. */
import java
from string path, string owner, string name, int arity
where
  path.matches("porting/source-ownership/fragments/phase5-comments/java/e/e/a/%.java") and
  exists(Callable c |
    (
      c.getFile().getRelativePath() = path or
      exists(Stmt bodyStatement |
        bodyStatement.getFile().getRelativePath() = path and
        bodyStatement.getEnclosingCallable() = c and
        not bodyStatement instanceof BlockStmt
      ) or
      c instanceof Constructor and c.getDeclaringType().getFile().getRelativePath() = path
    ) and
    owner = c.getDeclaringType().getName() and arity = c.getNumberOfParameters() and
    (c instanceof Constructor and name = "<init>" or not c instanceof Constructor and name = c.getName())
  )
select path, owner, name, arity
