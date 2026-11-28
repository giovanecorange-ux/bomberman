package org.timeruser;

import android.app.admin.DeviceAdminReceiver;
import android.content.Context;
import android.content.Intent;

public class TimerAdminReceiver extends DeviceAdminReceiver {
    @Override
    public void onEnabled(Context context, Intent intent) {
        super.onEnabled(context, intent);
    }

    @Override
    public CharSequence onDisableRequested(Context context, Intent intent) {
        return "Timer User está protegido com senha piramide. Desative pela tela de configuração.";
    }
}
