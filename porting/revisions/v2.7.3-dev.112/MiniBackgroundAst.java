import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.tools.*;
import javax.lang.model.element.*;
import com.sun.source.tree.*;
import com.sun.source.util.*;
/** Actual JDK type-bound source methods and lambda coordinates; no runtime execution. */
public class MiniBackgroundAst {
 public static void main(String[] args)throws Exception{
  JavaCompiler compiler=ToolProvider.getSystemJavaCompiler();
  try(StandardJavaFileManager f=compiler.getStandardFileManager(null,null,StandardCharsets.UTF_8)){
   List<String> src=Arrays.asList(args).subList(1,args.length);
   JavacTask task=(JavacTask)compiler.getTask(null,f,null,List.of("-proc:none","-source","8","-target","8","-cp",args[0]),null,f.getJavaFileObjectsFromStrings(src));
   var units=new ArrayList<CompilationUnitTree>();task.parse().forEach(units::add);task.analyze();
   Trees trees=Trees.instance(task);
   for(CompilationUnitTree cu:units){
    SourcePositions p=trees.getSourcePositions();LineMap m=cu.getLineMap();String file=java.nio.file.Path.of(cu.getSourceFile().toUri()).getFileName().toString();
    new TreePathScanner<Void,Void>(){
     String loc(Tree n){long s=p.getStartPosition(cu,n),e=p.getEndPosition(cu,n)-1;return m.getLineNumber(s)+","+m.getColumnNumber(s)+","+m.getLineNumber(e)+","+m.getColumnNumber(e);}
     public Void visitLambdaExpression(LambdaExpressionTree n,Void v){System.out.println("lambda\t"+file+"\t"+loc(n));return super.visitLambdaExpression(n,v);}
     public Void visitMethod(MethodTree n,Void v){
      Element a=trees.getElement(getCurrentPath());
      if(p.getStartPosition(cu,n)>=0&&p.getEndPosition(cu,n)>p.getStartPosition(cu,n)&&n.getBody()!=null&&p.getEndPosition(cu,n.getBody())>p.getStartPosition(cu,n.getBody())){
       if(!(a instanceof ExecutableElement x))throw new IllegalStateException("unbound source method");
       TypeElement owner=(TypeElement)x.getEnclosingElement();
       String binary=task.getElements().getBinaryName(owner).toString();
       System.out.println("method\t"+file+"\t"+binary+"\t"+n.getName()+"\t"+n.getParameters().size()+"\t"+loc(n)+"\t"+loc(n.getBody())+"\t"+(n.getBody().getStatements().isEmpty()?"empty":"body"));
      }
      return super.visitMethod(n,v);
     }
    }.scan(cu,null);
   }
  }
 }
}
