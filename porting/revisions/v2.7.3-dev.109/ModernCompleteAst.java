import javax.tools.*;
import com.sun.source.util.*;
import com.sun.source.tree.*;
import javax.lang.model.element.Modifier;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;

/** Parse source only with the real javac AST; no type inference or regex-only extraction. */
class ModernCompleteAst {
 static String b64(String x){return Base64.getEncoder().encodeToString(x.getBytes(StandardCharsets.UTF_8));}
 public static void main(String[] a)throws Exception{
  String raw=Files.readString(Path.of(a[0]),StandardCharsets.UTF_8);
  JavaCompiler cc=ToolProvider.getSystemJavaCompiler();
  DiagnosticCollector<JavaFileObject> diagnostics=new DiagnosticCollector<>();
  try(StandardJavaFileManager fm=cc.getStandardFileManager(diagnostics,null,StandardCharsets.UTF_8)){
   JavacTask t=(JavacTask)cc.getTask(null,fm,diagnostics,List.of("-proc:none"),null,fm.getJavaFileObjects(a[0]));
   for(CompilationUnitTree cu:t.parse()){
    SourcePositions pos=Trees.instance(t).getSourcePositions();LineMap lm=cu.getLineMap();
    new TreeScanner<Void,Void>(){
     int depth=0;
     String method="";
     long start(Tree n){return pos.getStartPosition(cu,n);}
     long end(Tree n){return pos.getEndPosition(cu,n);}
     String location(long x){return lm.getLineNumber(x)+"\t"+lm.getColumnNumber(x);}
     void need(boolean ok,String msg){if(!ok)throw new IllegalStateException(msg);}
     @Override public Void visitClass(ClassTree n,Void x){
       depth++;if(depth==1)need(n.getSimpleName().contentEquals("ModernShorts"),"outer class");
       Void r=super.visitClass(n,x);depth--;return r;
     }
     @Override public Void visitMethod(MethodTree n,Void x){
      String saved=method;method=n.getName().toString();
      if(depth==1&&n.getModifiers().getFlags().contains(Modifier.STATIC)){
       need(n.getBody()!=null&&n.getReturnType()!=null,"static method body required");
       int s=(int)start(n),o=(int)start(n.getBody()),e=(int)end(n.getReturnType());
       need(s>=0&&e>=s&&o>e&&raw.charAt(o)=='{',"method source anchor");
       String tail=raw.substring(e,o);
       Matcher m=Pattern.compile("(?<![A-Za-z0-9_$])"+Pattern.quote(method)+"\\s*\\(").matcher(tail);
       need(m.find(),"method name token");int ns=e+m.start(),ne=ns+method.length();need(!m.find(),"ambiguous declaration token");
       String args=String.join(",",n.getParameters().stream().map(q->q.getName().toString()).toList());
       System.out.printf("method\t%s\t%d\t%d\t%d\t%d\t%s\t%s\t%s\t%s\t%s\t%s\n",
         method,s,ns,ne,o,b64(raw.substring(s,o+1)),b64(args),n.getReturnType().toString().equals("void")?"1":"0",n.getParameters().size(),
         location(s),location(ns));
      }
      Void r=super.visitMethod(n,x);method=saved;return r;
     }
     @Override public Void visitLambdaExpression(LambdaExpressionTree n,Void x){
       long s=start(n),e=end(n)-1;need(s>=0&&e>=s,"lambda positions");
       System.out.printf("lambda\t%s\t%s\n",location(s),location(e));return super.visitLambdaExpression(n,x);
     }
     @Override public Void visitMethodInvocation(MethodInvocationTree n,Void x){
       String dest=n.getMethodSelect().toString();
       if(depth==1&&dest.startsWith("nicoidTraceComplete")){
        System.out.printf("edge\t%s\t%s\t%d\t%s\t%s\n",method,dest,n.getArguments().size(),location(start(n)),location(end(n)-1));
       }
       return super.visitMethodInvocation(n,x);
     }
    }.scan(cu,null);
   }
   for(var d:diagnostics.getDiagnostics())if(d.getKind()==Diagnostic.Kind.ERROR)throw new IllegalStateException(d.toString());
  }
 }
}
