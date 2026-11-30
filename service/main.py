# service/main.py - CORRIGIDO COM HORARIO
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
    # Padrão IGUAL ao main.py novo
    return {"inicio": "06:30", "fim": "23:30", "internet": True, "aviso": True, "ativo": False, "bloqueio_tela": True, "setup_concluido": False}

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
        intent = ctx.getPackageManager().getLaunchIntentForPackage("org.timeruser")
        if intent:
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT)
            ctx.startActivity(intent)
    except Exception as e: print(e)

def set_wifi(ativar):
    if not ANDROID: return
    try:
        ctx = get_context()
        wifi = ctx.getSystemService(Context.WIFI_SERVICE)
        wifi.setWifiEnabled(ativar)
    except: pass

# Fica em segundo plano
if ANDROID:
    try:
        service = PythonService.mService
        service.startForeground(1, service.getNotification())
        print("Service: startForeground OK")
    except Exception as e:
        print(f"Service foreground erro: {e}")

print("TimerUser Service COM HORARIO INICIADO")

ultimo = None
while True:
    try:
        cfg = carregar()
        # Só depois de apertar INICIAR CONFIGURAÇÃO
        if not cfg.get("setup_concluido", False):
            time.sleep(15)
            continue

        agora = datetime.now().strftime("%H:%M")
        fora = is_fora_horario(cfg.get("inicio","06:30"), cfg.get("fim","23:30"), agora)
        # CORRIGIDO: só bloqueia se estiver fora do horário E bloqueio ligado
        estado = "bloqueado" if (fora and cfg.get("bloqueio_tela", True)) else "liberado"

        if estado != ultimo:
            print(f"Service: {estado} - {agora}")
            ultimo = estado
            if estado == "bloqueado":
                if cfg.get("internet", True): set_wifi(False)
                trazer_app()
            else:
                if cfg.get("internet", True): set_wifi(True)
    except Exception as e:
        print(f"Erro Service: {e}")
    time.sleep(15)
