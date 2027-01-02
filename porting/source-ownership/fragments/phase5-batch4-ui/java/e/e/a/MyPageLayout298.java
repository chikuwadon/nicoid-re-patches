// Current-source proof projection. Only selected methods and complete nested
// listeners are owned; the other complex profile/measurement paths stay raw.
package e.e.a;
import android.app.Activity;
import android.content.Context;
import android.os.Build;
import android.net.Uri;
import android.util.TypedValue;
import android.view.View;
import android.widget.*;
import java.text.NumberFormat;
final class MyPageLayout298 {
    private MyPageLayout298(){}
    private static void decorative(View v){if(Build.VERSION.SDK_INT>=16)v.setImportantForAccessibility(2);v.setFocusable(false);v.setClickable(false);}
    private static int dp(Context c,int n){return PanelUi.dp(c,n);}
    private static float sp(Context c,float n){return TypedValue.applyDimension(2,n,c.getResources().getDisplayMetrics());}
    private static String tr(Context c,String ja,String en,String zh){return PanelUi.tr(c,ja,en,zh);}
    private static boolean avatarUrl(String url){
        if(url==null||!url.startsWith("https://")||url.length()>2048)return false;
        Uri u=Uri.parse(url);String host=u.getHost();
        if(u.getUserInfo()!=null||(u.getPort()!=-1&&u.getPort()!=443))return false;
        return "img.nicoprofile.nimg.jp".equals(host)||"secure-dcdn.cdn.nimg.jp".equals(host)||"img.cdn.nimg.jp".equals(host);
    }
    private static boolean validId(String id){
        if(id==null||id.isEmpty()||id.length()>20||id.charAt(0)=='0')return false;
        for(int i=0;i<id.length();i++)if(id.charAt(i)<'0'||id.charAt(i)>'9')return false;
        return true;
    }
    static String number(Object value){
        if(value==null)return "—";String s=value.toString();
        if(s.isEmpty()||s.length()>18)return "—";
        for(int i=0;i<s.length();i++)if(s.charAt(i)<'0'||s.charAt(i)>'9')return "—";
        try{return NumberFormat.getIntegerInstance().format(Long.parseLong(s));}catch(NumberFormatException e){return "—";}
    }
    static final class Bio implements View.OnClickListener {
        private boolean expanded;private final TextView view;
        Bio(TextView view){this.view=view;}
        public void onClick(View v){boolean was=expanded;expanded=!was;view.setMaxLines(!was?Integer.MAX_VALUE:2);}
    }
    static final class Service implements View.OnClickListener {
        private final Activity a;private final int route;
        Service(Activity a,int route){this.a=a;this.route=route;}
        public void onClick(View v){if(!a.isFinishing()&&MyPageRoutes298.available(route,null))MyPageRoutes298.open(a,route,null);}
    }
}
