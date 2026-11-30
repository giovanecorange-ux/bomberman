# service/main.py - VERSÃO SIMPLIFICADA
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
                # Procura nos 2 lugares, app e service usam o mesmo arquivo agora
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
    # Padrão simplificado - sem horário, só ATIVO
    return {"internet": True, "aviso": True, "ativo": False}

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

# --- ISSO QUE FAZ FICAR EM SEGUNDO PLANO ---
if ANDROID:
    try:
        service = PythonService.mService
        # Cria notificação fixa "Proteção ativa"
        service.startForeground(1, service.getNotification())
        print("Service: startForeground OK - não vai morrer")
    except Exception as e:
        print(f"Service foreground erro: {e}")

print("TimerUser Service SIMPLIFICADO INICIADO")

ultimo = None
while True:
    try:
        cfg = carregar()
        # Só funciona depois que apertar INICIAR na tela de config
        if not cfg.get("ativo", False):
            time.sleep(15)
            continue

        # SIMPLIFICADO: se ativo = True, sempre bloqueia quando o app não está na frente
        # O desbloqueio é pela senha "piramide" na tela de bloqueio
        estado = "bloqueado" if cfg.get("aviso", True) else "liberado"

        if estado != ultimo:
            print(f"Service: {estado} - {datetime.now().strftime('%H:%M')}")
            ultimo = estado
            if estado == "bloqueado":
                if cfg.get("internet", True): set_wifi(False)
                trazer_app()
            else:
                if cfg.get("internet", True): set_wifi(True)
    except Exception as e:
        print(f"Erro Service: {e}")
    time.sleep(15)
