package e.e.a;
import java.util.function.BiPredicate;
/** Only a deterministic host boundary double; real app filter body is unchanged. */
public final class ContentFilter {
 public static final class Rules {
  private final BiPredicate<String,String> check;
  public Rules(BiPredicate<String,String> check){this.check=check;}
  public boolean blocked(String title,String owner){return check.test(title,owner);}
 }
}
