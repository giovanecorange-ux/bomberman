package org.timeruser;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import org.kivy.android.PythonService;

public class TimerBootReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        if (intent == null || intent.getAction() == null) return;

        String action = intent.getAction();
        if (Intent.ACTION_BOOT_COMPLETED.equals(action) ||
            "android.intent.action.QUICKBOOT_POWERON".equals(action)) {

            Intent serviceIntent = new Intent(context, PythonService.class);
            serviceIntent.putExtra("androidPrivate", context.getPackageName());
            serviceIntent.putExtra("androidArgument", context.getFilesDir().getAbsolutePath());
            serviceIntent.putExtra("serviceEntrypoint", "service/main.py");
            serviceIntent.putExtra("pythonHome", context.getFilesDir().getAbsolutePath() + "/app");
            serviceIntent.putExtra("pythonPath", context.getFilesDir().getAbsolutePath() + "/app:" + context.getFilesDir().getAbsolutePath() + "/app/lib");
            serviceIntent.putExtra("serviceTitle", "Timer User");
            serviceIntent.putExtra("serviceDescription", "Proteção ativa - Toque para abrir");

            try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    context.startForegroundService(serviceIntent);
                } else {
                    context.startService(serviceIntent);
                }
            } catch (Exception e) {
                try { context.startService(serviceIntent); } catch (Exception ignored) {}
            }
            // SEM startActivity aqui! O Android bloqueia.
            // A tela de bloqueio vai ser mostrada pelo service/main.py com overlay
        }
    }
}
