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

# CORRIGIDO: Procura o config em todos os lugares possíveis do Kivy
def carregar_config():
    caminhos = [
        "timeruser_config.json",
        "/data/data/org.timeruser/files/app/timeruser_config.json",
        "/sdcard/timeruser_config.json",
    ]
    # Tenta pegar o caminho real do app
    if ANDROID:
        try:
            files_dir = PythonActivity.mActivity.getFilesDir().getAbsolutePath()
            caminhos.insert(0, os.path.join(files_dir, "timeruser_config.json"))
            caminhos.insert(0, os.path.join(files_dir, "app", "timeruser_config.json"))
        except:
            pass

    for caminho in caminhos:
        if os.path.exists(caminho):
            try:
                with open(caminho, "r") as f:
                    cfg = json.load(f)
                    print(f"Service: config carregada de {caminho}: {cfg}")
                    return cfg
            except Exception as e:
                print(f"Service erro ler {caminho}: {e}")
    return {"inicio": "06:30", "fim": "23:30", "bloqueio_tela": True, "internet": True, "setup_concluido": False}

def trazer_app_para_frente():
    if not ANDROID:
        return
    try:
        activity = PythonActivity.mActivity
        intent = activity.getPackageManager().getLaunchIntentForPackage("org.timeruser")
        if intent:
            # CORRIGIDO: Não cria várias telas, só traz a que já existe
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

ultimo_estado = None  # CORRIGIDO: Só age quando o estado MUDA, não a cada 10s

# Loop infinito - fica rodando pra sempre em segundo plano
while True:
    try:
        cfg = carregar_config()

        # CORRIGIDO 1.4: Se ainda não fez o setup de 3 passos, NÃO bloqueia
        if not cfg.get("setup_concluido", False):
            print("Service: aguardando setup de 3 passos...")
            time.sleep(15)
            continue

        agora = datetime.now().strftime("%H:%M")
        fora_horario = not (cfg["inicio"] <= agora <= cfg["fim"])
        
        # CORRIGIDO: Só faz algo se mudou de liberado -> bloqueado ou vice-versa
        estado_atual = "bloqueado" if (fora_horario and cfg.get("bloqueio_tela", True)) else "liberado"

        if estado_atual != ultimo_estado:
            print(f"Service: MUDANCA DE ESTADO -> {estado_atual} - {agora}")
            ultimo_estado = estado_atual

            if estado_atual == "bloqueado":
                print(f"TimerUser BLOQUEIO ATIVO - {agora}")
                # 1. Desliga internet se ativado
                if cfg.get("internet", True):
                    set_wifi_service(False)
                # 2. Traz app para frente UMA VEZ só
                trazer_app_para_frente()
            else:
                print(f"TimerUser liberado - {agora}")
                if cfg.get("internet", True):
                    set_wifi_service(True)
        else:
            # Já está no estado certo, só garante que o app continua na frente se for bloqueio
            # Mas só a cada 60s, não a cada 10s, para não travar o celular
            if estado_atual == "bloqueado":
                # Verifica de 1 em 1 minuto se o usuário conseguiu minimizar
                # O app principal já faz isso a cada 0.5s, aqui é só backup
                pass
            
    except Exception as e:
        print(f"Erro Service: {e}")
    
    # CORRIGIDO: 15 segundos é o suficiente e gasta menos bateria
    time.sleep(15)
