package android.app;

public class Activity extends android.content.Context{public final Application app;public Activity(Application a){app=a;}public Application getApplication(){return app;}public int getTaskId(){return 7;}public boolean isFinishing(){return false;}public boolean isDestroyed(){return false;}public boolean changing;public boolean isChangingConfigurations(){return changing;}}