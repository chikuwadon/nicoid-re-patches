import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.ArrayDeque;
import javax.tools.*;
import com.sun.source.tree.*;
import com.sun.source.util.*;
public class InlineNextAst {
    public static void main(String[] args) throws Exception {
        JavaCompiler c=ToolProvider.getSystemJavaCompiler();
        try(StandardJavaFileManager fm=c.getStandardFileManager(null,null,StandardCharsets.UTF_8)){
            JavacTask t=(JavacTask)c.getTask(null,fm,null,List.of("-proc:none"),null,fm.getJavaFileObjects(args));
            Trees tr=Trees.instance(t);
            for(CompilationUnitTree u:t.parse()){
                System.out.println("file\t"+java.nio.file.Path.of(u.getSourceFile().toUri()).getFileName());
                SourcePositions p=tr.getSourcePositions(); LineMap l=u.getLineMap();
                new TreeScanner<Void,Void>(){
                    ArrayDeque<String> owners=new ArrayDeque<>();
                    String pos(Tree n){long a=p.getStartPosition(u,n),b=p.getEndPosition(u,n)-1;return l.getLineNumber(a)+","+l.getColumnNumber(a)+","+l.getLineNumber(b)+","+l.getColumnNumber(b);}
                    @Override public Void visitClass(ClassTree cls,Void v){owners.push(cls.getSimpleName().toString());try{return super.visitClass(cls,v);}finally{owners.pop();}}
                    @Override public Void visitMethod(MethodTree m,Void v){
                        if(m.getBody()!=null)System.out.println("method\t"+owners.peek()+"\t"+m.getName()+"\t"+m.getParameters().size()+"\t"+(m.getParameters().isEmpty()?"":m.getParameters().get(0).getType())+"\t"+(m.getBody().getStatements().isEmpty()?"empty":"body")+"\t"+pos(m.getBody().getStatements().isEmpty()?m:m.getBody()));
                        return super.visitMethod(m,v);
                    }
                }.scan(u,null);
            }
        }
    }
}
