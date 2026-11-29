import time
import json
import os
from datetime import datetime

try:
    from jnius import autoclass
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    PythonService = autoclass('org.kivy.android.PythonService')
    Intent = autoclass('android.content.Intent')
    Context = autoclass('android.content.Context')
    ANDROID = True
except:
    ANDROID = False

# CORRIGIDO: Funciona mesmo sem Activity aberta (no BOOT)
def get_context():
    if not ANDROID:
        return None
    try:
        # 1. Tenta pelo Service (funciona no boot)
        if PythonService.mService is not None:
            return PythonService.mService
    except:
        pass
    try:
        # 2. Tenta pela Activity (quando o app já está aberto)
        if PythonActivity.mActivity is not None:
            return PythonActivity.mActivity
    except:
        pass
    return None

def get_arq():
    if ANDROID:
        ctx = get_context()
        if ctx is not None:
            try:
                files_dir = ctx.getFilesDir().getAbsolutePath()
                for p in [
                    os.path.join(files_dir, "app", "timeruser_config.json"),
                    os.path.join(files_dir, "timeruser_config.json"),
                ]:
                    if os.path.exists(p):
                        return p
                return os.path.join(files_dir, "app", "timeruser_config.json")
            except Exception as e:
                print(f"Service get_arq erro: {e}")
    return "timeruser_config.json"

def carregar_config():
    arq = get_arq()
    if os.path.exists(arq):
        try:
            with open(arq, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Service erro ler {arq}: {e}")
    return {"inicio": "06:30", "fim": "23:30", "bloqueio_tela": True, "internet": True, "setup_concluido": False}

def is_fora_horario(inicio, fim, agora):
    if inicio <= fim:
        return not (inicio <= agora <= fim)
    else:
        return not (agora >= inicio or agora <= fim)

def trazer_app_para_frente():
    if not ANDROID:
        return
    try:
        ctx = get_context()
        if ctx is None:
            return
        # CORRIGIDO: Pacote certo
        intent = ctx.getPackageManager().getLaunchIntentForPackage("org.timeruser")
        if intent:
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT | Intent.FLAG_ACTIVITY_SINGLE_TOP)
            ctx.startActivity(intent)
            print("Service: app trazido para frente")
    except Exception as e:
        print(f"Service erro ao abrir app: {e}")

def set_wifi_service(ativar):
    if not ANDROID:
        return
    try:
        ctx = get_context()
        if ctx is None:
            return
        wifi = ctx.getSystemService(Context.WIFI_SERVICE)
        wifi.setWifiEnabled(ativar)
        print(f"Service: wifi {'ligado' if ativar else 'desligado'}")
    except Exception as e:
        print(f"Service erro wifi: {e}")

print("TimerUser Service INICIADO - Versao 1.5 - BOOT OK")

ultimo_estado = None

while True:
    try:
        cfg = carregar_config()
        if not cfg.get("setup_concluido", False):
            print("Service: aguardando setup de 2 passos...")
            time.sleep(15)
            continue

        agora = datetime.now().strftime("%H:%M")
        fora_horario = is_fora_horario(cfg["inicio"], cfg["fim"], agora)
        estado_atual = "bloqueado" if (fora_horario and cfg.get("bloqueio_tela", True)) else "liberado"

        if estado_atual != ultimo_estado:
            print(f"Service: MUDANCA DE ESTADO -> {estado_atual} - {agora}")
            ultimo_estado = estado_atual
            if estado_atual == "bloqueado":
                print(f"TimerUser BLOQUEIO ATIVO - {agora}")
                if cfg.get("internet", True):
                    set_wifi_service(False)
                trazer_app_para_frente()
            else:
                print(f"TimerUser liberado - {agora}")
                if cfg.get("internet", True):
                    set_wifi_service(True)
    except Exception as e:
        print(f"Erro Service: {e}")
    time.sleep(15)
