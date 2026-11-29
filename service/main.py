import time
import json
import os
from datetime import datetime

try:
    from jnius import autoclass
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    Intent = autoclass('android.content.Intent')
    Context = autoclass('android.content.Context')
    ANDROID = True
except:
    ANDROID = False

# CORRIGIDO: Mesmo caminho do main.py - usa user_data_dir
def get_arq():
    if ANDROID:
        try:
            # No service, o files dir do app e o mesmo
            files_dir = PythonActivity.mActivity.getFilesDir().getAbsolutePath()
            # Tenta primeiro o user_data_dir que o main.py usa
            for p in [
                os.path.join(files_dir, "app", "timeruser_config.json"),
                os.path.join(files_dir, "timeruser_config.json"),
                "/data/data/org.timeruser/files/app/timeruser_config.json",
            ]:
                if os.path.exists(p):
                    return p
            return os.path.join(files_dir, "app", "timeruser_config.json")
        except:
            pass
    return "timeruser_config.json"

def carregar_config():
    arq = get_arq()
    if os.path.exists(arq):
        try:
            with open(arq, "r") as f:
                cfg = json.load(f)
                return cfg
        except Exception as e:
            print(f"Service erro ler {arq}: {e}")
    return {"inicio": "06:30", "fim": "23:30", "bloqueio_tela": True, "internet": True, "setup_concluido": False}

# CORRIGIDO: Atravessa meia-noite
def is_fora_horario(inicio, fim, agora):
    if inicio <= fim:
        return not (inicio <= agora <= fim)
    else:
        return not (agora >= inicio or agora <= fim)

def trazer_app_para_frente():
    if not ANDROID:
        return
    try:
        activity = PythonActivity.mActivity
        # CORRIGIDO: Pacote certo org.timeruser.timeruser
        intent = activity.getPackageManager().getLaunchIntentForPackage("org.timeruser.timeruser")
        if not intent:
            # Fallback para pacote antigo
            intent = activity.getPackageManager().getLaunchIntentForPackage("org.timeruser")
        if intent:
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT | Intent.FLAG_ACTIVITY_SINGLE_TOP)
            activity.startActivity(intent)
            print("Service: app trazido para frente")
    except Exception as e:
        print(f"Service erro ao abrir app: {e}")

def set_wifi_service(ativar):
    if not ANDROID:
        return
    try:
        wifi = PythonActivity.mActivity.getSystemService(Context.WIFI_SERVICE)
        wifi.setWifiEnabled(ativar)
        print(f"Service: wifi {'ligado' if ativar else 'desligado'}")
    except Exception as e:
        print(f"Service erro wifi: {e}")

print("TimerUser Service INICIADO - Versao 1.4")

ultimo_estado = None

while True:
    try:
        cfg = carregar_config()
        if not cfg.get("setup_concluido", False):
            print("Service: aguardando setup de 3 passos...")
            time.sleep(15)
            continue

        agora = datetime.now().strftime("%H:%M")
        # CORRIGIDO: Usa funcao meia-noite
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
