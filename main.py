import os, json, time, subprocess
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.utils import platform

SENHA = "piramide"  # senha fica só aqui dentro, nunca aparece na tela
CONFIG = "config.json"
ARQUIVO_LIBERACAO = "liberacao.txt"

def carregar_config():
    if os.path.exists(CONFIG):
        try:
            with open(CONFIG) as f: return json.load(f)
        except: pass
    return {"inicio": "06:30", "fim": "22:30", "bloqueio_tempo": "15"}

def salvar_config(c):
    with open(CONFIG, "w") as f: json.dump(c, f)

def esta_em_horario_bloqueio():
    c = carregar_config()
    try:
        agora_min = int(time.strftime("%H"))*60 + int(time.strftime("%M"))
        ini = int(c["inicio"].split(":")[0])*60 + int(c["inicio"].split(":")[1])
        fim = int(c["fim"].split(":")[0])*60 + int(c["fim"].split(":")[1])
        if ini < fim:
            bloqueado = ini <= agora_min or agora_min >= fim
            # logica: fora do intervalo permitido = bloqueado
            # ex: inicio 06:30 fim 22:30 -> bloqueado se agora < 06:30 ou agora >= 22:30
            bloqueado = agora_min < ini or agora_min >= fim
        else:
            bloqueado = agora_min >= fim and agora_min < ini
    except:
        bloqueado = False
    # verifica liberação temporaria
    if os.path.exists(ARQUIVO_LIBERACAO):
        try:
            with open(ARQUIVO_LIBERACAO) as f:
                ate = float(f.read().strip())
                if time.time() < ate:
                    return False
        except: pass
    return bloqueado

def is_admin_ativo():
    if platform != 'android': return False
    try:
        from jnius import autoclass
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        DevicePolicyManager = autoclass('android.app.admin.DevicePolicyManager')
        ComponentName = autoclass('android.content.ComponentName')
        activity = PythonActivity.mActivity
        dpm = activity.getSystemService(activity.DEVICE_POLICY_SERVICE)
        comp = ComponentName(activity, autoclass('org.timeruser.TimerAdminReceiver'))
        return dpm.isAdminActive(comp)
    except: return False

class TelaSleep(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = BoxLayout(orientation='vertical', padding=30, spacing=15)
        lay.add_widget(Label(text="Horario de descanso", font_size='26sp', bold=True, size_hint_y=0.3))
        lay.add_widget(Label(text="DISPOSITIVO BLOQUEADO", font_size='18sp', color=(1,0.2,0.2,1), bold=True, size_hint_y=0.1))
        lay.add_widget(Label(text="Digite a senha:", size_hint_y=0.1))
        self.campo = TextInput(hint_text="", password=True, multiline=False, size_hint_y=0.12, font_size='20sp')
        self.campo.bind(on_text_validate=self.checar)
        lay.add_widget(self.campo)
        self.lbl_erro = Label(text="", color=(1,0.3,0.3,1), size_hint_y=0.06)
        lay.add_widget(self.lbl_erro)
        btn = Button(text="Desbloquear", size_hint_y=0.13, background_color=(0.2,0.5,0.8,1), bold=True)
        btn.bind(on_release=self.checar)
        lay.add_widget(btn)
        self.add_widget(lay)
    def on_enter(self):
        self.campo.text = ""; self.lbl_erro.text = ""
        Clock.schedule_once(lambda dt: setattr(self.campo, 'focus', True), 0.3)
    def checar(self, *a):
        if self.campo.text.strip() == SENHA:
            mins = int(carregar_config().get("bloqueio_tempo", "15"))
            with open(ARQUIVO_LIBERACAO, "w") as f: f.write(str(time.time() + mins*60))
            self.manager.current = 'principal'
        else:
            self.lbl_erro.text = "Senha incorreta"
            self.campo.text = ""

class TelaPrincipal(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = BoxLayout(orientation='vertical', padding=20, spacing=10)
        lay.add_widget(Label(text="Corange Software", font_size='22sp', bold=True, size_hint_y=0.08))
        lay.add_widget(Label(text="Contribua com o Desenvolvedor PIX 51993359782", font_size='13sp', color=(0.2,0.9,0.2,1), bold=True, size_hint_y=0.06))
        lay.add_widget(Label(text="Bloquear tela no horario de dormir", font_size='17sp', bold=True, size_hint_y=0.08))
        c = carregar_config()
        lay.add_widget(Label(text="Inicio (libera):", size_hint_y=0.06))
        self.inicio = TextInput(text=c["inicio"], multiline=False, size_hint_y=0.08, font_size='18sp', halign='center')
        lay.add_widget(self.inicio)
        lay.add_widget(Label(text="Fim (bloqueia):", size_hint_y=0.06))
        self.fim = TextInput(text=c["fim"], multiline=False, size_hint_y=0.08, font_size='18sp', halign='center')
        lay.add_widget(self.fim)
        lay.add_widget(Label(text="Tempo liberado apos senha (min):", size_hint_y=0.06))
        self.tempo = Spinner(text=c["bloqueio_tempo"], values=('5','10','15','30','60'), size_hint_y=0.08)
        lay.add_widget(self.tempo)
        self.lbl_admin = Label(text="Protecao ativa", color=(0.2,0.9,0.2,1), bold=True, size_hint_y=0.06)
        lay.add_widget(self.lbl_admin)
        btn_salvar = Button(text="SALVAR CONFIGURACAO", size_hint_y=0.11, background_color=(0.1,0.6,0.2,1), bold=True)
        btn_salvar.bind(on_release=self.salvar)
        lay.add_widget(btn_salvar)
        btn_admin = Button(text="Ativar / Desativar Protecao", size_hint_y=0.1, background_color=(0.8,0.3,0.1,1))
        btn_admin.bind(on_release=self.trocar_admin)
        lay.add_widget(btn_admin)
        self.lbl_status = Label(text="", size_hint_y=0.06)
        lay.add_widget(self.lbl_status)
        self.add_widget(lay)
    def on_enter(self):
        self.atualizar_admin()
        # se estiver em horario de bloqueio, vai pra tela de bloqueio
        if esta_em_horario_bloqueio():
            Clock.schedule_once(lambda dt: setattr(self.manager, 'current', 'sleep'), 0.2)
    def atualizar_admin(self):
        if is_admin_ativo():
            self.lbl_admin.text = "Protecao ativa"; self.lbl_admin.color = (0.2,0.9,0.2,1)
        else:
            self.lbl_admin.text = "Protecao inativa - toque abaixo para ativar"; self.lbl_admin.color = (1,0.5,0,1)
    def salvar(self, *a):
        salvar_config({"inicio": self.inicio.text.strip(), "fim": self.fim.text.strip(), "bloqueio_tempo": self.tempo.text})
        self.lbl_status.text = "Salvo!"
        if esta_em_horario_bloqueio():
            self.manager.current = 'sleep'
        Clock.schedule_once(lambda dt: setattr(self.lbl_status, 'text', ''), 2)
    def trocar_admin(self, *a):
        if platform != 'android': return
        try:
            from jnius import autoclass
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            ComponentName = autoclass('android.content.ComponentName')
            Intent = autoclass('android.content.Intent')
            DevicePolicyManager = autoclass('android.app.admin.DevicePolicyManager')
            activity = PythonActivity.mActivity
            comp = ComponentName(activity, autoclass('org.timeruser.TimerAdminReceiver'))
            dpm = activity.getSystemService(activity.DEVICE_POLICY_SERVICE)
            if dpm.isAdminActive(comp):
                # Para desativar, precisa da senha - abre tela de bloqueio que pede senha
                # Só desativa se digitar senha na tela de bloqueio
                self.manager.current = 'sleep'
                self.lbl_status.text = "Digite a senha para desativar a protecao"
            else:
                intent = Intent(DevicePolicyManager.ACTION_ADD_DEVICE_ADMIN)
                intent.putExtra(DevicePolicyManager.EXTRA_DEVICE_ADMIN, comp)
                intent.putExtra("android.app.extra.ADD_EXPLANATION", "Timer User precisa de protecao para funcionar")
                activity.startActivity(intent)
        except Exception as e:
            self.lbl_status.text = f"Erro: {e}"
        Clock.schedule_once(lambda dt: self.atualizar_admin(), 1)

class TimerApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(TelaPrincipal(name='principal'))
        sm.add_widget(TelaSleep(name='sleep'))
        # verifica a cada 2 segundos se entrou em horario de bloqueio
        Clock.schedule_interval(self.verificar, 2)
        return sm
    def verificar(self, dt):
        try:
            if self.root.current == 'principal' and esta_em_horario_bloqueio():
                self.root.current = 'sleep'
        except: pass
    def on_start(self):
        if esta_em_horario_bloqueio():
            self.root.current = 'sleep'
        # pede admin na primeira vez
        if platform == 'android' and not is_admin_ativo():
            Clock.schedule_once(lambda dt: self.root.get_screen('principal').trocar_admin(), 1)

if __name__ == '__main__':
    TimerApp().run()
