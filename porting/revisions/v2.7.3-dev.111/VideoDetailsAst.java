import java.nio.charset.StandardCharsets;
import java.util.List;
import javax.tools.*;
import com.sun.source.tree.*;
import com.sun.source.util.*;

/** Exact actual named method/lambda locations; parser does not compile stubs. */
public class VideoDetailsAst {
    public static void main(String[] args) throws Exception {
        JavaCompiler compiler = ToolProvider.getSystemJavaCompiler();
        try (StandardJavaFileManager f = compiler.getStandardFileManager(null, null, StandardCharsets.UTF_8)) {
            JavacTask task = (JavacTask)compiler.getTask(null, f, null, List.of("-proc:none"), null, f.getJavaFileObjects(args[0]));
            Trees trees = Trees.instance(task);
            for (CompilationUnitTree cu : task.parse()) {
                SourcePositions p = trees.getSourcePositions();
                LineMap m = cu.getLineMap();
                new TreeScanner<Void,Void>() {
                    String position(Tree node) {
                        long s=p.getStartPosition(cu,node), e=p.getEndPosition(cu,node)-1;
                        return m.getLineNumber(s)+","+m.getColumnNumber(s)+","+m.getLineNumber(e)+","+m.getColumnNumber(e);
                    }
                    public Void visitLambdaExpression(LambdaExpressionTree n, Void v) {
                        System.out.println("lambda\t"+position(n));
                        return super.visitLambdaExpression(n,v);
                    }
                    public Void visitMethod(MethodTree n,Void v) {
                        if (n.getBody()!=null && !n.getBody().getStatements().isEmpty())
                            System.out.println("method\t"+n.getName()+"\t"+n.getParameters().size()+"\t"+position(n.getBody()));
                        return super.visitMethod(n,v);
                    }
                }.scan(cu,null);
            }
        }
    }
}
