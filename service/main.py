# service/main.py - CORRIGIDO COM HORARIO + PACOTE CERTO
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

# CORRIGIDO: pacote real do Buildozer = domain + name
PACOTE = "org.timeruser.timeruser"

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
                for p in [os.path.join(files, "app", "timeruser_config.json"),
                          os.path.join(files, "timeruser_config.json")]:
                    if os.path.exists(p): return p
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
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT | Intent.FLAG_ACTIVITY_SINGLE_TOP)
            ctx.startActivity(intent)
    except Exception as e: print(e)

def set_wifi(ativar):
    if not ANDROID: return
    try:
        ctx = get_context()
        wifi = ctx.getSystemService(Context.WIFI_SERVICE)
        wifi.setWifiEnabled(ativar)
    except: pass

if ANDROID:
    try:
        service = PythonService.mService
        # Tenta com notificação, se falhar tenta sem
        try:
            service.startForeground(1, service.getNotification())
        except:
            from jnius import autoclass
            NotificationBuilder = autoclass('android.app.Notification$Builder')
            service.startForeground(1, NotificationBuilder(service).build())
        print("Service: startForeground OK")
    except Exception as e:
        print(f"Service foreground erro: {e}")

print("TimerUser Service COM HORARIO INICIADO")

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
        # Se já está bloqueado, continua forçando o app pra frente a cada 10s
        elif estado == "bloqueado":
            trazer_app()
    except Exception as e:
        print(f"Erro Service: {e}")
    time.sleep(10)
