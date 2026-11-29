import time
import json
import os
from datetime import datetime

def carregar_config():
    # tenta achar o arquivo de config
    for caminho in ["timeruser_config.json", "/data/data/org.timeruser/files/app/timeruser_config.json"]:
        if os.path.exists(caminho):
            try:
                with open(caminho, "r") as f:
                    return json.load(f)
            except:
                pass
    return {"inicio": "06:30", "fim": "23:30", "bloqueio_tela": True, "internet": True}

# Loop infinito - fica rodando pra sempre em segundo plano
while True:
    try:
        cfg = carregar_config()
        agora = datetime.now().strftime("%H:%M")
        fora_horario = not (cfg["inicio"] <= agora <= cfg["fim"])
        
        if fora_horario and cfg.get("bloqueio_tela", True):
            print(f"TimerUser BLOQUEIO ATIVO - {agora}")
        else:
            print(f"TimerUser liberado - {agora}")
            
    except Exception as e:
        print(f"Erro: {e}")
    
    time.sleep(10)
