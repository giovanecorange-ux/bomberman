from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.checkbox import CheckBox
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.popup import Popup
from kivy.core.window import Window
import json, os
from datetime import datetime, timedelta

ARQ = "timeruser_config.json"
SENHA_MESTRE = "piramide"

def salvar(d):
    try:
        with open(ARQ, "w") as f: json.dump(d, f)
    except: pass

def carregar():
    if os.path.exists(ARQ):
        try:
            with open(ARQ, "r") as f: return json.load(f)
        except: pass
    return {"inicio": "06:30", "fim": "23:30", "internet": True, "aviso": True, "ativo": True, "bloqueio_tela": True, "setup_concluido": False}

def is_fora_horario(inicio, fim, agora):
    if inicio <= fim:
        return not (inicio <= agora <= fim)
    else:
        return not (agora >= inicio or agora <= fim)

try:
    from jnius import autoclass
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    Context = autoclass('android.content.Context')
    ANDROID = True
except:
    ANDROID = False

def set_internet(ativar):
    if not ANDROID: return
    try:
        wifi = PythonActivity.mActivity.getSystemService(Context.WIFI_SERVICE)
        wifi.setWifiEnabled(ativar)
    except: pass

def voltar_para_frente():
    if not ANDROID: return
    try:
        a = PythonActivity.mActivity
        a.moveTaskToFront(a.getTaskId(), 0)
    except: pass

def esconder_botoes():
    if not ANDROID: return
    try:
        View = autoclass("android.view.View")
        decor = PythonActivity.mActivity.getWindow().getDecorView()
        decor.setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN)
    except: pass

class TelaConfig(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        cfg = carregar()
        self.ja_autenticado = False
        lay = BoxLayout(orientation='vertical', padding=20, spacing=12)
        lay.add_widget(Label(text="Timer User", font_size='30sp', bold=True, color=(0.2,0.8,1,1), size_hint_y=0.12))
        lay.add_widget(Label(text="PIX 51993359782", font_size='11sp', color=(0.2,1,0.2,1), bold=True, size_hint_y=0.04))
        lay.add_widget(Label(text="Horario de permissao de uso:", bold=True, size_hint_y=0.06, font_size='13sp'))

        horarios = BoxLayout(size_hint_y=0.11, spacing=10)
        self.txt_inicio = TextInput(text=cfg.get("inicio","06:30"), multiline=False, halign='center', font_size='18sp')
        self.txt_fim = TextInput(text=cfg.get("fim","23:30"), multiline=False, halign='center', font_size='18sp')
        horarios.add_widget(Label(text="Inicio:", font_size='13sp')); horarios.add_widget(self.txt_inicio)
        horarios.add_widget(Label(text="Fim:", font_size='13sp')); horarios.add_widget(self.txt_fim)
        lay.add_widget(horarios)

        box1 = BoxLayout(size_hint_y=0.11)
        self.chk_internet = CheckBox(active=cfg.get("internet", True), size_hint_x=0.12)
        box1.add_widget(self.chk_internet)
        box1.add_widget(Label(text="Desabilitar Internet no bloqueio", font_size='12sp'))
        lay.add_widget(box1)

        box2 = BoxLayout(size_hint_y=0.11)
        self.chk_aviso = CheckBox(active=cfg.get("aviso", True), size_hint_x=0.12)
        box2.add_widget(self.chk_aviso)
        box2.add_widget(Label(text="Mostrar tela 'Hora de dormir!'", font_size='12sp'))
        lay.add_widget(box2)

        btn = Button(text="INICIAR CONFIGURAÇÃO", background_color=(0.15,0.6,0.15,1), size_hint_y=0.14, bold=True)
        btn.bind(on_release=self.iniciar)
        lay.add_widget(btn)
        self.add_widget(lay)

    def iniciar(self, *a):
        salvar({
            "inicio": self.txt_inicio.text.strip() or "06:30",
            "fim": self.txt_fim.text.strip() or "23:30",
            "internet": self.chk_internet.active,
            "aviso": self.chk_aviso.active,
            "bloqueio_tela": True,
            "ativo": True,
            "setup_concluido": True
        })
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            activity = PythonActivity.mActivity
            intent = Intent(activity, autoclass('org.kivy.android.PythonService'))
            intent.putExtra("serviceEntrypoint", "service/main.py")
            activity.startForegroundService(intent)
        except: pass
        self.manager.verificar_horario()

    def on_enter(self):
        if not self.ja_autenticado and carregar().get("setup_concluido"):
            box = BoxLayout(orientation='vertical', padding=20, spacing=10)
            box.add_widget(Label(text="Digite a senha dos pais:"))
            campo = TextInput(password=True, multiline=False); lbl = Label(text="", color=(1,0,0,1))
            box.add_widget(campo); box.add_widget(lbl)
            btn = Button(text="Entrar"); box.add_widget(btn)
            popup = Popup(title="Senha dos pais", content=box, size_hint=(0.85,0.5), auto_dismiss=False)
            def confirmar(*a):
                if campo.text.strip().lower() == SENHA_MESTRE:
                    popup.dismiss(); self.ja_autenticado = True
                else: lbl.text = "Senha incorreta!"
            btn.bind(on_release=confirmar); popup.open()

class TelaSleep(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.tempo = 300
        self.ev1 = None; self.ev2 = None
        lay = BoxLayout(orientation='vertical', padding=30, spacing=15)
        self.lbl = Label(text="Hora de dormir!", font_size='26sp', bold=True, size_hint_y=0.25)
        self.lbl_msg = Label(text="Vai dormir.\nO celular vai desligar em 5:00", font_size='18sp', size_hint_y=0.25)
        self.campo = TextInput(hint_text="Senha do responsável", password=True, multiline=False, size_hint_y=0.11, font_size='18sp', background_color=(0.2,0.2,0.2,1), foreground_color=(1,1,1,1))
        self.campo.bind(on_text_validate=self.checar)
        self.erro = Label(text="", color=(1,0.3,0.3,1), size_hint_y=0.06)
        btn = Button(text="Desbloquear", size_hint_y=0.13, background_color=(0.2,0.5,0.8,1), bold=True)
        btn.bind(on_release=self.checar)
        lay.add_widget(self.lbl); lay.add_widget(self.lbl_msg); lay.add_widget(self.campo); lay.add_widget(self.erro); lay.add_widget(btn)
        self.add_widget(lay)

    def on_enter(self):
        cfg = carregar()
        if cfg.get("internet"): set_internet(False)
        self.tempo = 300
        esconder_botoes()
        if self.ev1: self.ev1.cancel()
        self.ev1 = Clock.schedule_interval(lambda dt: (voltar_para_frente(), esconder_botoes()), 0.5)
        if self.ev2: self.ev2.cancel()
        self.ev2 = Clock.schedule_interval(self.contagem, 1)
        self.campo.text = ""; self.erro.text = ""

    def contagem(self, dt):
        self.tempo -= 1
        m, s = self.tempo // 60, self.tempo % 60
        self.lbl_msg.text = f"Vai dormir.\nDesligando em {m}:{s:02d}\nDigite a senha para continuar"
        if self.tempo <= 0:
            if self.ev2: self.ev2.cancel()
            return False
        return True

    def on_leave(self):
        if self.ev1: self.ev1.cancel()
        if self.ev2: self.ev2.cancel()

    def checar(self, *a):
        if self.campo.text.strip().lower() == SENHA_MESTRE:
            if self.ev1: self.ev1.cancel()
            if self.ev2: self.ev2.cancel()
            set_internet(True)
            try:
                cfg = carregar()
                h, m = map(int, cfg["inicio"].split(":"))
                agora = datetime.now()
                lib = agora.replace(hour=h, minute=m, second=0, microsecond=0)
                if lib <= agora: lib += timedelta(days=1)
                self.manager.liberado_ate = lib
            except:
                self.manager.liberado_ate = datetime.now() + timedelta(hours=8)
            self.manager.current = "config"
        else:
            self.erro.text = "Senha incorreta!"; self.campo.text = ""

class Gerenciador(ScreenManager):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.add_widget(TelaConfig(name="config"))
        self.add_widget(TelaSleep(name="sleep"))
        self.liberado_ate = None
        Window.bind(on_keyboard=self.bloquear_voltar)
        Clock.schedule_once(lambda dt: self.verificar_horario(), 0.5)
        Clock.schedule_interval(lambda dt: self.verificar_horario(), 2)

    def bloquear_voltar(self, window, key, *args):
        if key in (27, 82) and self.current == "sleep":
            voltar_para_frente(); return True
        return False

    def verificar_horario(self):
        cfg = carregar()
        if not cfg.get("setup_concluido"): return
        if self.liberado_ate and datetime.now() < self.liberado_ate: return
        if not cfg.get("bloqueio_tela"):
            if self.current == "sleep": self.current = "config"
            return
        try:
            agora = datetime.now().strftime("%H:%M")
            fora = is_fora_horario(cfg["inicio"], cfg["fim"], agora)
            if fora:
                if cfg.get("internet"): set_internet(False)
                if self.current != "sleep": self.current = "sleep"
                voltar_para_frente()
            else:
                if cfg.get("internet"): set_internet(True)
                if self.current == "sleep": self.current = "config"
        except Exception as e: print(e)

class TimerUserApp(App):
    def build(self): return Gerenciador()
    def on_pause(self):
        if self.root and self.root.current == "sleep":
            Clock.schedule_once(lambda dt: voltar_para_frente(), 0.1)
        return True

if __name__ == "__main__":
    TimerUserApp().run()
