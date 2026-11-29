import time
import json
import os
from datetime import datetime

try:
    from jnius import autoclass
    ANDROID = True
except:
    ANDROID = False

def carregar_config():
    for caminho in ["timeruser_config.json", "/data/data/org.timeruser/files/app/timeruser_config.json"]:
        if os.path.exists(caminho):
            try:
                with open(caminho, "r") as f:
                    return json.load(f)
            except:
                pass
    return {"inicio": "06:30", "fim": "23:30", "bloqueio_tela": True, "internet": True}

def trazer_app_para_frente():
    if not ANDROID:
        return
    try:
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        Intent = autoclass('android.content.Intent')
        activity = PythonActivity.mActivity
        # Abre o app mesmo se estiver fechado
        intent = activity.getPackageManager().getLaunchIntentForPackage("org.timeruser")
        if intent:
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT | Intent.FLAG_ACTIVITY_SINGLE_TOP)
            activity.startActivity(intent)
            print("Service: app trazido para frente")
    except Exception as e:
        print(f"Service erro ao abrir app: {e}")

# Loop infinito - fica rodando pra sempre em segundo plano
while True:
    try:
        cfg = carregar_config()
        agora = datetime.now().strftime("%H:%M")
        fora_horario = not (cfg["inicio"] <= agora <= cfg["fim"])
        
        if fora_horario and cfg.get("bloqueio_tela", True):
            print(f"TimerUser BLOQUEIO ATIVO - {agora}")
            # CORRIGIDO: agora ele realmente abre o app para mostrar a tela de bloqueio
            trazer_app_para_frente()
        else:
            print(f"TimerUser liberado - {agora}")
            
    except Exception as e:
        print(f"Erro: {e}")
    
    time.sleep(10)
