package org.timeruser;
import android.accessibilityservice.AccessibilityService;
import android.view.accessibility.AccessibilityEvent;
import java.util.Arrays;
import java.util.List;
public class TimerAccessibilityService extends AccessibilityService {
    private static final List<String> BLOCKED = Arrays.asList("xvideos","pornhub","xnxx","redtube","onlyfans");
    @Override
    public void onAccessibilityEvent(AccessibilityEvent event) {
        if (event == null) return;
        String url = "";
        if (event.getText() != null) url = event.getText().toString().toLowerCase();
        for (String site : BLOCKED) {
            if (url.contains(site)) {
                performGlobalAction(GLOBAL_ACTION_BACK);
                break;
            }
        }
    }
    @Override public void onInterrupt() {}
}
