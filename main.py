from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.checkbox import CheckBox
from kivy.uix.screenmanager import Screen, ScreenManager
import json, os
from datetime import datetime

ARQ = "timeruser_config.json"
SENHA_MESTRE = "piramide"

# --- TENTA PEGAR FUNÇÕES DO ANDROID ---
try:
    from jnius import autoclass, cast
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    Context = autoclass('android.content.Context')
    ANDROID = True
except:
    ANDROID = False

def salvar_config(d):
    with open(ARQ, "w") as f: json.dump(d, f)

def carregar_config():
    if os.path.exists(ARQ):
        try:
            with open(ARQ, "r") as f: return json.load(f)
        except: pass
    return {"inicio": "06:30", "fim": "23:30", "whatsapp": False, "internet": False, "bloqueio_tela": True}

def set_wifi(ativar):
    """Liga/desliga WiFi de verdade no Android"""
    if not ANDROID: return
    try:
        activity = PythonActivity.mActivity
        wifi = activity.getSystemService(Context.WIFI_SERVICE)
        wifi.setWifiEnabled(ativar)
    except Exception as e:
        print("Erro WiFi:", e)

def voltar_para_frente():
    """Traz o app de volta quando tenta minimizar"""
    if not ANDROID: return
    try:
        activity = PythonActivity.mActivity
        Intent = autoclass('android.content.Intent')
        intent = Intent(activity, activity.getClass())
        intent.addFlags(0x10000000 | 0x20000000) # FLAG_ACTIVITY_REORDER_TO_FRONT
        activity.startActivity(intent)
    except Exception as e:
        print("Erro voltar:", e)

class TelaConfig(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.config = carregar_config()
        lay = BoxLayout(orientation='vertical', padding=20, spacing=12)
        lay.add_widget(Label(text="Timer User", font_size='32sp', bold=True, color=(0.2,0.8,1,1), size_hint_y=0.15))
        lay.add_widget(Label(text="Horário de permissão de uso:", bold=True, size_hint_y=0.08))
        horarios = BoxLayout(size_hint_y=0.12, spacing=10)
        self.txt_inicio = TextInput(text=self.config["inicio"], multiline=False, halign='center', font_size='20sp')
        self.txt_fim = TextInput(text=self.config["fim"], multiline=False, halign='center', font_size='20sp')
        horarios.add_widget(Label(text="Início:"))
        horarios.add_widget(self.txt_inicio)
        horarios.add_widget(Label(text="Fim:"))
        horarios.add_widget(self.txt_fim)
        lay.add_widget(horarios)
        lay.add_widget(Label(text="Permissões:", bold=True, size_hint_y=0.08))
        self.add_permissao(lay, "Whatsapp", "whatsapp")
        self.add_permissao(lay, "Acesso a Internet", "internet")
        self.add_permissao(lay, "Bloquear tela. (Mostra Tela de Bloqueio Sleep)", "bloqueio_tela")
        btn_salvar = Button(text="SALVAR CONFIGURAÇÃO", background_color=(0.15,0.75,0.25,1), size_hint_y=0.15, bold=True)
        btn_salvar.bind(on_release=self.salvar)
        lay.add_widget(btn_salvar)
        self.add_widget(lay)

    def add_permissao(self, lay, titulo, chave):
        box = BoxLayout(size_hint_y=0.1)
        chk = CheckBox(active=self.config.get(chave, False))
        chk.bind(active=lambda inst, val: self.config.__setitem__(chave, val))
        box.add_widget(chk)
        box.add_widget(Label(text=titulo, halign='left'))
        lay.add_widget(box)

    def salvar(self, *a):
        self.config["inicio"] = self.txt_inicio.text
        self.config["fim"] = self.txt_fim.text
        salvar_config(self.config)
        self.manager.verificar_horario()

class TelaSleep(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = BoxLayout(orientation='vertical', padding=30, spacing=15)
        lay.add_widget(Label(text="Telefone está em horário de dormir", font_size='24sp', bold=True, color=(1,1,1,1), size_hint_y=0.3))
        lay.add_widget(Label(text="Digite a senha do Monitor para desbloquear:", font_size='16sp', size_hint_y=0.1))
        # CORRIGIDO: agora tem hint e fundo visível
        self.campo_senha = TextInput(hint_text="Digite a senha...", password=True, multiline=False, size_hint_y=0.15, font_size='20sp', background_color=(1,1,1,1), foreground_color=(0,0,0,1))
        self.campo_senha.bind(on_text_validate=self.checar_senha)
        lay.add_widget(self.campo_senha)
        self.lbl_erro = Label(text="", color=(1,0.3,0.3,1), size_hint_y=0.1)
        lay.add_widget(self.lbl_erro)
        btn_monitor = Button(text="Monitor", size_hint_y=0.15, background_color=(0.3,0.3,0.3,1))
        btn_monitor.bind(on_release=self.checar_senha)
        lay.add_widget(btn_monitor)
        self.add_widget(lay)

    def checar_senha(self, *a):
        if self.campo_senha.text.strip().lower() == SENHA_MESTRE:
            self.campo_senha.text = ""
            self.lbl_erro.text = ""
            # Libera internet ao desbloquear
            set_wifi(True)
            self.manager.current = "config"
        else:
            self.lbl_erro.text = "Senha incorreta!"
            self.campo_senha.text = ""

class Gerenciador(ScreenManager):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.add_widget(TelaConfig(name="config"))
        self.add_widget(TelaSleep(name="sleep"))
        self.add_widget(TelaSleep(name="sleep_check"))
        # CORRIGIDO: verifica na hora e a cada 5 segundos
        Clock.schedule_once(self.verificar_horario, 0.5)
        Clock.schedule_interval(self.verificar_horario, 5)

    def verificar_horario(self, *a):
        cfg = carregar_config()
        if not cfg.get("bloqueio_tela"): return
        try:
            agora = datetime.now().strftime("%H:%M")
            fora_horario = not (cfg["inicio"] <= agora <= cfg["fim"])
            if fora_horario:
                # Se marcou bloquear internet, desliga WiFi
                if cfg.get("internet") == False:
                    set_wifi(False)
                if self.current != "sleep":
                    self.current = "sleep"
                # Traz de volta se tentar minimizar
                voltar_para_frente()
            else:
                # Dentro do horário, garante WiFi ligado
                if cfg.get("internet"):
                    set_wifi(True)
        except Exception as e:
            print(e)

# CORRIGIDO: Nome certo aqui!
class TimerUserApp(App):
    def build(self):
        return Gerenciador()

    # CORRIGIDO: Não deixa minimizar / pausar
    def on_pause(self):
        # Se estiver em horário de dormir, volta na hora
        try:
            if self.root.current == "sleep":
                voltar_para_frente()
                return True
        except: pass
        return True

    def on_resume(self):
        if self.root:
            self.root.verificar_horario()

if __name__ == "__main__":
    TimerUserApp().run()
