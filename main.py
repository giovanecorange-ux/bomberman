from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.clock import Clock
from datetime import datetime, timedelta
import json
import os

KV = '''
ScreenManager:
    PrincipalScreen:
    BloqueioScreen:

<PrincipalScreen>:
    name: 'principal'
    BoxLayout:
        orientation: 'vertical'
        padding: 20
        spacing: 12
        Label:
            text: 'Corange Software'
            font_size: '28sp'
            bold: True
            size_hint_y: None
            height: 40
        Label:
            text: 'PIX 51 99335-9782'
            font_size: '16sp'
            size_hint_y: None
            height: 30
        Label:
            id: status
            text: 'Configure o horário'
            font_size: '16sp'
        Label:
            text: 'Hora início do uso (ex: 07:00)'
            size_hint_y: None
            height: 30
        TextInput:
            id: hora_inicio
            hint_text: '07:00'
            multiline: False
            size_hint_y: None
            height: 50
        Label:
            text: 'Hora de dormir / fim do uso (ex: 22:00)'
            size_hint_y: None
            height: 30
        TextInput:
            id: hora_fim
            hint_text: '22:00'
            multiline: False
            size_hint_y: None
            height: 50
        Label:
            text: 'Senha dos pais'
            size_hint_y: None
            height: 30
        TextInput:
            id: senha_pais
            hint_text: 'Crie uma senha'
            password: True
            multiline: False
            size_hint_y: None
            height: 50
        Button:
            text: 'SALVAR CONFIGURAÇÃO'
            size_hint_y: None
            height: 60
            on_release: app.salvar_config_tela()
        Label:
            id: aviso_salvo
            text: ''
            color: 0,1,0,1

<BloqueioScreen>:
    name: 'bloqueio'
    BoxLayout:
        orientation: 'vertical'
        padding: 20
        spacing: 20
        canvas.before:
            Color:
                rgba: 0,0,0,1
            Rectangle:
                pos: self.pos
                size: self.size
        Label:
            text: 'HORA DE DORMIR'
            font_size: '40sp'
            bold: True
        Label:
            id: hora_atual
            text: ''
        Label:
            text: 'Wi-Fi e Dados Móveis desligados'
            font_size: '16sp'
        TextInput:
            id: senha_input
            hint_text: 'Senha mestra'
            password: True
            multiline: False
            size_hint_y: None
            height: 50
            on_text_validate: root.verifica_senha()
        Button:
            text: 'DESBLOQUEAR'
            size_hint_y: None
            height: 60
            on_release: root.verifica_senha()
        Label:
            id: aviso
            text: ''
            color: 1,0,0,1
'''

class PrincipalScreen(Screen):
    pass

class BloqueioScreen(Screen):
    def on_enter(self):
        Window.bind(on_keyboard=self.bloqueia)
        Window.fullscreen = 'auto'
        Window.borderless = True
        self.ids.senha_input.text = ""
        self.ids.aviso.text = ""
        self.atualiza_hora()
        self.event = Clock.schedule_interval(lambda dt: self.atualiza_hora(), 1)
        self.bip_event = Clock.schedule_interval(lambda dt: self.fazer_bip(), 2)
        self.fazer_bip()

    def on_leave(self):
        Window.unbind(on_keyboard=self.bloqueia)
        Window.fullscreen = False
        Window.borderless = False
        try:
            Clock.unschedule(self.event)
            Clock.unschedule(self.bip_event)
        except:
            pass

    def atualiza_hora(self):
        self.ids.hora_atual.text = datetime.now().strftime("%H:%M:%S")

    def fazer_bip(self):
        try:
            from jnius import autoclass
            ToneGenerator = autoclass('android.media.ToneGenerator')
            AudioManager = autoclass('android.media.AudioManager')
            tone = ToneGenerator(AudioManager.STREAM_ALARM, 100)
            tone.startTone(ToneGenerator.TONE_CDMA_ALERT_CALL_GUARD, 600)
        except:
            try:
                import winsound
                winsound.Beep(800, 500)
            except:
                print("BIP!")

    def bloqueia(self, window, key, *args):
        if key in [27, 82]:
            return True
        return False

    def verifica_senha(self):
        app = App.get_running_app()
        digitada = self.ids.senha_input.text.strip()
        # AGORA SÓ PIRAMIDE FECHA
        if digitada == "piramide":
            app.set_liberacao_temporaria()
            app.ligar_internet(True)
            app.desbloquear()
        else:
            self.ids.aviso.text = "Senha incorreta! Fale com o suporte 51 99335-9782"
            self.ids.senha_input.text = ""

class TimerApp(App):
    def build(self):
        self.config_file = os.path.join(self.user_data_dir, "config.json")
        self.load_config()
        sm = Builder.load_string(KV)
        Clock.schedule_interval(lambda dt: self.check_horario(), 10)
        Clock.schedule_once(lambda dt: self.check_horario(), 1)
        Clock.schedule_once(lambda dt: self.carregar_tela(), 0.5)
        return sm

    def load_config(self):
        try:
            with open(self.config_file, 'r') as f:
                self.config_data = json.load(f)
        except:
            self.config_data = {"hora_inicio": "07:00", "hora_fim": "22:00", "senha": "1234", "liberado_ate": 0}

    def save_config(self):
        with open(self.config_file, 'w') as f:
            json.dump(self.config_data, f)

    def carregar_tela(self):
        try:
            p = self.root.get_screen('principal')
            p.ids.hora_inicio.text = self.config_data.get("hora_inicio", "07:00")
            p.ids.hora_fim.text = self.config_data.get("hora_fim", "22:00")
            p.ids.senha_pais.text = self.config_data.get("senha", "")
            p.ids.status.text = f"Liberado: {self.config_data['hora_inicio']} até {self.config_data['hora_fim']}"
        except:
            pass

    def salvar_config_tela(self):
        p = self.root.get_screen('principal')
        self.config_data["hora_inicio"] = p.ids.hora_inicio.text or "07:00"
        self.config_data["hora_fim"] = p.ids.hora_fim.text or "22:00"
        if p.ids.senha_pais.text and p.ids.senha_pais.text != "****":
            self.config_data["senha"] = p.ids.senha_pais.text
        self.config_data["liberado_ate"] = 0
        self.save_config()
        p.ids.status.text = f"Liberado: {self.config_data['hora_inicio']} até {self.config_data['hora_fim']}"
        p.ids.aviso_salvo.text = "Salvo!"

    def set_liberacao_temporaria(self):
        try:
            h, m = map(int, self.config_data.get("hora_inicio", "07:00").split(":"))
        except:
            h, m = 7, 0
        proximo = datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)
        if datetime.now() >= proximo:
            proximo += timedelta(days=1)
        self.config_data["liberado_ate"] = proximo.timestamp()
        self.save_config()

    def _hora_para_min(self, s):
        try:
            h, m = map(int, s.split(":"))
            return h*60 + m
        except:
            return 0

    def check_horario(self):
        agora = datetime.now()
        agora_min = agora.hour*60 + agora.minute
        inicio = self._hora_para_min(self.config_data.get("hora_inicio", "07:00"))
        fim = self._hora_para_min(self.config_data.get("hora_fim", "22:00"))
        if self.config_data.get("liberado_ate", 0) > agora.timestamp():
            return
        if inicio <= fim:
            deve_bloquear = not (inicio <= agora_min < fim)
        else:
            deve_bloquear = not (agora_min >= inicio or agora_min < fim)
        if deve_bloquear and self.root.current != 'bloqueio':
            self.bloquear()
        elif not deve_bloquear and self.root.current == 'bloqueio':
            self.ligar_internet(True)
            self.desbloquear()

    def bloquear(self):
        self.ligar_internet(False)
        self.root.current = 'bloqueio'
        Window.raise_window()
        Window.fullscreen = 'auto'

    def desbloquear(self):
        if self.root.current == 'bloqueio':
            self.root.current = 'principal'
            Window.fullscreen = False

    def ligar_internet(self, ligar):
        try:
            from jnius import autoclass
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            activity = PythonActivity.mActivity
            context = activity.getApplicationContext()
            wifi_service = context.getSystemService(activity.WIFI_SERVICE)
            try:
                wifi_service.setWifiEnabled(ligar)
            except Exception as e:
                print("WiFi erro:", e)
        except Exception as e:
            print("Internet erro:", e)

    def on_pause(self):
        return True

    def on_resume(self):
        Clock.schedule_once(lambda dt: self.check_horario(), 0.5)
        if self.root.current == 'bloqueio':
            Window.fullscreen = 'auto'
            Window.raise_window()

TimerApp().run()
