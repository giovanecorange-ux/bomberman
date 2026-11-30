# service/main.py - CORRIGIDO FINAL
import time, json, os
from datetime import datetime

try:
    from jnius import autoclass
    PythonService = autoclass('org.kivy.android.PythonService')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    Intent = autoclass('android.content.Intent')
    Context = autoclass('android.content.Context')
    ANDROID = True
except:
    ANDROID = False

# CORRIGIDO: pacote real do buildozer.spec = org.corange.timeruser
PACOTE = "org.corange.timeruser"

def get_context():
    if not ANDROID: return None
    try:
        if PythonService.mService is not None:
            return PythonService.mService
    except: pass
    try:
        if PythonActivity.mActivity is not None:
            return PythonActivity.mActivity
    except: pass
    return None

def get_arq():
    if ANDROID:
        ctx = get_context()
        if ctx is not None:
            try:
                files = ctx.getFilesDir().getAbsolutePath()
                # MESMO CAMINHO DO main.py
                return os.path.join(files, "app", "timeruser_config.json")
            except: pass
    return "timeruser_config.json"

def carregar():
    arq = get_arq()
    if os.path.exists(arq):
        try:
            with open(arq, "r") as f: return json.load(f)
        except: pass
    return {"inicio": "06:30", "fim": "23:30", "internet": True, "aviso": True, "ativo": True, "bloqueio_tela": True, "setup_concluido": False}

def is_fora_horario(inicio, fim, agora):
    if inicio <= fim:
        return not (inicio <= agora <= fim)
    else:
        return not (agora >= inicio or agora <= fim)

def trazer_app():
    if not ANDROID: return
    try:
        ctx = get_context()
        if ctx is None: return
        intent = ctx.getPackageManager().getLaunchIntentForPackage(PACOTE)
        if intent:
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT | Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP)
            ctx.startActivity(intent)
            print("Service: trouxe app pra frente")
    except Exception as e:
        print(f"trazer_app erro: {e}")

def set_wifi(ativar):
    if not ANDROID: return
    try:
        ctx = get_context()
        wifi = ctx.getSystemService(Context.WIFI_SERVICE)
        wifi.setWifiEnabled(ativar)
    except: pass

# --- FOREGROUND CORRIGIDO ---
if ANDROID:
    try:
        service = PythonService.mService
        try:
            service.startForeground(1, service.getNotification())
        except:
            NotificationBuilder = autoclass('android.app.Notification$Builder')
            NotificationChannel = autoclass('android.app.NotificationChannel')
            NotificationManager = autoclass('android.app.NotificationManager')
            try:
                manager = service.getSystemService(Context.NOTIFICATION_SERVICE)
                channel = NotificationChannel("timer_channel", "TimerUser", NotificationManager.IMPORTANCE_LOW)
                manager.createNotificationChannel(channel)
                builder = NotificationBuilder(service, "timer_channel")
            except:
                builder = NotificationBuilder(service)
            builder.setContentTitle("TimerUser ativo")
            builder.setContentText("Controlando horário em segundo plano")
            builder.setOngoing(True)
            service.startForeground(1, builder.build())
        print("Service: startForeground OK")
    except Exception as e:
        print(f"Service foreground erro: {e}")

print("TimerUser Service INICIADO")

ultimo = None
while True:
    try:
        cfg = carregar()
        if not cfg.get("setup_concluido", False):
            time.sleep(10)
            continue
        agora = datetime.now().strftime("%H:%M")
        fora = is_fora_horario(cfg.get("inicio","06:30"), cfg.get("fim","23:30"), agora)
        estado = "bloqueado" if (fora and cfg.get("bloqueio_tela", True)) else "liberado"
        if estado != ultimo:
            print(f"Service: {estado} - {agora}")
            ultimo = estado
            if estado == "bloqueado":
                if cfg.get("internet", True): set_wifi(False)
                trazer_app()
            else:
                if cfg.get("internet", True): set_wifi(True)
        elif estado == "bloqueado":
            # FORÇA A CADA 5s - NÃO DEIXA FECHAR A TELA
            trazer_app()
    except Exception as e:
        print(f"Erro Service: {e}")
    time.sleep(5)
