from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.checkbox import CheckBox
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.core.window import Window
import json, os

ARQ = "timeruser_config.json"
SENHA_MESTRE = "piramide"

def salvar(d):
    with open(ARQ, "w") as f: json.dump(d, f)
def carregar():
    if os.path.exists(ARQ):
        try:
            with open(ARQ, "r") as f: return json.load(f)
        except: pass
    return {"internet": True, "aviso": True, "ativo": False}

# --- TELA 1: CONFIG SIMPLIFICADA ---
class TelaConfig(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        cfg = carregar()
        lay = BoxLayout(orientation='vertical', padding=30, spacing=20)
        lay.add_widget(Label(text="Timer User", font_size='30sp', bold=True))
        
        # Switch 1 - Internet
        box1 = BoxLayout(size_hint_y=0.15)
        self.chk_internet = CheckBox(active=cfg.get("internet", True))
        box1.add_widget(self.chk_internet)
        box1.add_widget(Label(text="Desabilitar Internet no bloqueio"))
        lay.add_widget(box1)

        # Switch 2 - Aviso
        box2 = BoxLayout(size_hint_y=0.15)
        self.chk_aviso = CheckBox(active=cfg.get("aviso", True))
        box2.add_widget(self.chk_aviso)
        box2.add_widget(Label(text="Mostrar tela 'Hora de dormir!'"))
        lay.add_widget(box2)

        # Unico botão
        btn = Button(text="INICIAR CONFIGURAÇÃO", background_color=(0.15,0.6,0.15,1), size_hint_y=0.2, bold=True)
        btn.bind(on_release=self.iniciar)
        lay.add_widget(btn)
        self.add_widget(lay)

    def iniciar(self, *a):
        salvar({"internet": self.chk_internet.active, "aviso": self.chk_aviso.active, "ativo": True})
        # Liga o serviço em segundo plano
        try:
            from jnius import autoclass
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            Intent = autoclass('android.content.Intent')
            activity = PythonActivity.mActivity
            intent = Intent(activity, autoclass('org.kivy.android.PythonService'))
            intent.putExtra("serviceEntrypoint", "service/main.py")
            activity.startForegroundService(intent)
        except: pass
        self.manager.current = "sleep"

# --- TELA 2: BLOQUEIO ---
class TelaSleep(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.tempo = 300
        lay = BoxLayout(orientation='vertical', padding=30, spacing=15)
        self.lbl = Label(text="Hora de dormir!\nDesligando em 5:00", font_size='22sp', bold=True)
        self.campo = TextInput(hint_text="Senha do responsável", password=True, multiline=False)
        self.erro = Label(text="", color=(1,0,0,1))
        btn = Button(text="Desbloquear", background_color=(0.2,0.5,0.8,1))
        btn.bind(on_release=self.checar)
        lay.add_widget(self.lbl); lay.add_widget(self.campo); lay.add_widget(self.erro); lay.add_widget(btn)
        self.add_widget(lay)

    def on_enter(self):
        cfg = carregar()
        if not cfg.get("aviso", True):
            self.lbl.text = "DISPOSITIVO BLOQUEADO"
        self.tempo = 300
        Clock.schedule_interval(self.contagem, 1)

    def contagem(self, dt):
        self.tempo -= 1
        m, s = self.tempo // 60, self.tempo % 60
        self.lbl.text = f"Hora de dormir!\nDesligando em {m}:{s:02d}"
        if self.tempo <= 0:
            Window.clearcolor = (0,0,0,1)
            return False
        return True

    def checar(self, *a):
        # Corrige o erro da senha: tira espaço, minúsculo, sem acento
        digitada = self.campo.text.strip().lower().replace("â","a").replace("á","a")
        if digitada == "piramide":
            self.manager.current = "config"
        else:
            self.erro.text = "Senha incorreta!"
            self.campo.text = ""

class Gerenciador(ScreenManager):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.add_widget(TelaConfig(name="config"))
        self.add_widget(TelaSleep(name="sleep"))
        self.current = "config"

class TimerUserApp(App):
    def build(self): return Gerenciador()
    def on_pause(self): return True # Não deixa o Android pausar, fica em segundo plano

if __name__ == "__main__":
    TimerUserApp().run()
