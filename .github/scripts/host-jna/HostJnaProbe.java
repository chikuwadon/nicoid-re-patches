import com.sun.jna.*;
import com.sun.jna.platform.linux.LibC;
import com.sun.jna.platform.win32.Kernel32;
import com.sun.jna.platform.win32.WinNT;
import com.sun.jna.platform.win32.WinDef.USHORTByReference;
import com.sun.jna.win32.*;
import java.lang.reflect.Method;
import java.util.concurrent.TimeUnit;

public final class HostJnaProbe {
    public interface Wow extends StdCallLibrary {
        boolean IsWow64Process2(WinNT.HANDLE process, USHORTByReference processMachine, USHORTByReference nativeMachine);
    }
    private static void require(boolean b, String message) { if (!b) throw new AssertionError(message); }
    private static boolean call(String c, String method) throws Exception {
        return (Boolean)Class.forName(c).getMethod(method).invoke(null);
    }
    private static void missingProviderFallback() throws Exception {
        java.util.List<java.net.URL> urls=new java.util.ArrayList<>();
        for(String entry:System.getProperty("java.class.path").split(java.util.regex.Pattern.quote(java.io.File.pathSeparator)))
            if(entry.endsWith(".jar")) urls.add(new java.io.File(entry).toURI().toURL());
        try(java.net.URLClassLoader isolated=new java.net.URLClassLoader(urls.toArray(new java.net.URL[0]),ClassLoader.getPlatformClassLoader()) {
            @Override protected Class<?> loadClass(String name,boolean resolve) throws ClassNotFoundException {
                if(name.equals("com.sun.jna.platform.mac.SystemB")||name.equals("com.sun.jna.platform.win32.Kernel32")) throw new ClassNotFoundException(name);
                return super.loadClass(name,resolve);
            }
        }) {
            Class<?> analytics=Class.forName("com.android.tools.analytics.CommonMetricsDataKt",true,isolated);
            Class<?> common=Class.forName("com.android.utils.ComputerArchUtilsKt",true,isolated);
            for(String method:new String[]{"isRosetta","isWindowsArm64"})
                require(Boolean.FALSE.equals(analytics.getMethod(method).invoke(null)),"failure fallback "+method);
            require(Boolean.FALSE.equals(common.getMethod("access$computeIsRosetta").invoke(null)),"failure fallback common");
        }
    }
    public static void main(String[] args) throws Exception {
        if(args.length!=1) throw new AssertionError("expected JNA version");
        String version = args[0] + " ";
        require(Native.class.getPackage().getImplementationVersion().startsWith(version),"wrong core version");
        require(LibC.class.getPackage().getImplementationVersion().startsWith(version),"wrong platform version");
        missingProviderFallback();
        String analytics="com.android.tools.analytics.CommonMetricsDataKt";
        if (Platform.isWindows()) {
            USHORTByReference process=new USHORTByReference(), host=new USHORTByReference();
            Wow api=Native.load("kernel32",Wow.class,W32APIOptions.DEFAULT_OPTIONS);
            require(api.IsWow64Process2(Kernel32.INSTANCE.GetCurrentProcess(),process,host),"IsWow64Process2 native failure");
            int machine=host.getValue().intValue() & 0xffff;
            require(machine!=0,"unknown native architecture");
            boolean arm64=(machine==0xaa64);
            require(call(analytics,"isWindowsArm64")==arm64,"AGP vs actual IsWow64Process2 mismatch");
            System.out.println("RESULT Win32 nativeMachine="+machine+" processMachine="+(process.getValue().intValue()&0xffff)+" AGP-ARM64="+arm64);
        } else if (Platform.isMac()) {
            Process q=new ProcessBuilder("/usr/sbin/sysctl","-in","sysctl.proc_translated").redirectErrorStream(true).start();
            require(q.waitFor(5,TimeUnit.SECONDS)&&q.exitValue()==0,"sysctl command failed");
            String output=new String(q.getInputStream().readAllBytes(),java.nio.charset.StandardCharsets.UTF_8).trim();
            require(output.isEmpty()||output.equals("0")||output.equals("1"),"unexpected proc_translated");
            boolean translated=output.equals("1");
            ClassLoader loader=HostJnaProbe.class.getClassLoader();
            Class<?> sys=Class.forName("com.sun.jna.platform.mac.SystemB",true,loader);
            Method m=sys.getMethod("sysctlbyname",String.class,Pointer.class,com.sun.jna.ptr.IntByReference.class,Pointer.class,int.class);
            require(m.getReturnType()==Integer.TYPE&&sys.getField("INSTANCE").get(null)!=null,"AGP reflective ABI");
            // Independent native positive control (no translation key required on an Intel or native arm runner).
            // Size words are represented at the host's native width, including the output length.
            Memory out=new Memory(128),size=new Memory(Native.SIZE_T_SIZE);
            if(Native.SIZE_T_SIZE==8) size.setLong(0,out.size()); else size.setInt(0,(int)out.size());
            Object zero=(Native.SIZE_T_SIZE==8)?(Object)Long.valueOf(0):Integer.valueOf(0);
            int rc=NativeLibrary.getInstance("System").getFunction("sysctlbyname").invokeInt(new Object[]{"kern.ostype",out,size,Pointer.NULL,zero});
            require(rc==0 && "Darwin".equals(out.getString(0)),"Darwin native positive control");
            require(call(analytics,"isRosetta")==translated,"AGP analytics Rosetta result differs from sysctl");
            require(call("com.android.utils.ComputerArchUtilsKt","access$computeIsRosetta")==translated,"AGP common Rosetta result differs from sysctl");
            System.out.println("RESULT Darwin native/AGP translated="+translated+" key="+(output.isEmpty()?"absent":output));
        } else if (Platform.isLinux()) {
            NativeLibrary libc=NativeLibrary.getInstance(Platform.C_LIBRARY_NAME);
            int pid=libc.getFunction("getpid").invokeInt(new Object[0]);
            require(pid==ProcessHandle.current().pid(),"Linux native getpid");
            Memory m=new Memory(16);m.setString(0,"nicoid");
            require(libc.getFunction("strlen").invokeLong(new Object[]{m})==6,"Linux strlen");
            LibC.Sysinfo info=new LibC.Sysinfo();
            require(LibC.INSTANCE.sysinfo(info)==0 && info.uptime.longValue()>0,"Linux platform sysinfo");
            System.out.println("RESULT Linux real native core/platform");
        } else throw new AssertionError("uncovered host OS");
    }
}
