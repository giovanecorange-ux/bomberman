package org.timeruser;

import android.app.admin.DeviceAdminReceiver;
import android.content.Context;
import android.content.Intent;
import android.widget.Toast;

public class TimerAdminReceiver extends DeviceAdminReceiver {
    @Override
    public CharSequence onDisableRequested(Context context, Intent intent) {
        // Essa mensagem aparece quando o usuario tenta desativar o admin pra desinstalar
        return "Timer User esta protegendo seu celular. Para desinstalar, abra o app e digite a senha piramide em: Proteger desinstalacao";
    }

    @Override
    public void onDisabled(Context context, Intent intent) {
        Toast.makeText(context, "Protecao Timer User desativada", Toast.LENGTH_LONG).show();
        super.onDisabled(context, intent);
    }

    @Override
    public void onEnabled(Context context, Intent intent) {
        Toast.makeText(context, "Protecao Timer User ativada", Toast.LENGTH_LONG).show();
        super.onEnabled(context, intent);
    }
}
