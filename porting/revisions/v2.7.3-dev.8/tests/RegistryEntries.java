import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
class RegistryEntries implements Opcodes {
    public static void main(String[] a)throws Exception {
        byte[] b;
        try(ZipFile z=new ZipFile(a[0])) {
            b=z.getInputStream(z.getEntry("app/nicoid/patches/LegacyOkHttpPrune262.class")).readAllBytes();
        }
        ClassNode c=new ClassNode();new ClassReader(b).accept(c,0);
        MethodNode m=c.methods.stream().filter(x->x.name.equals("<clinit>") && x.desc.equals("()V")).findFirst().orElseThrow();
        // Registry is the descriptor strings in the <clinit> initialization scope,
        // distinct from constant-pool signatures/substring matches or later use.
        Set<String> s=new TreeSet<>();
        for(AbstractInsnNode n:m.instructions.toArray()) {
            if(n instanceof LdcInsnNode ldc && ldc.cst instanceof String x && x.matches("L[^;\\s]+;")) s.add(x);
        }
        for(String x:s)System.out.println(x);
    }
}
