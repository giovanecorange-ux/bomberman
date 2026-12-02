from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.clock import Clock
from datetime import datetime
import json
import os
from jnius import autoclass, cast

KV = '''
ScreenManager:
    PrincipalScreen:
    BloqueioScreen:

<PrincipalScreen>:
    name: 'principal'
    BoxLayout:
        orientation: 'vertical'
        padding: 20
        spacing: 10
        Label:
            text: 'Timer User - Configurado'
        Label:
            id: status
            text: 'Liberado: 08:00 as 23:00'
        Button:
            text: 'BLOQUEAR AGORA (teste)'
            on_release: app.bloquear()
        Label:
            text: 'Senha pra sair: piramide'
            font_size: '12sp'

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
        TextInput:
            id: senha_input
            hint_text: 'Senha'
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

    def on_leave(self):
        Window.unbind(on_keyboard=self.bloqueia)
        Window.fullscreen = False
        Window.borderless = False
        Clock.unschedule(self.event)

    def atualiza_hora(self):
        self.ids.hora_atual.text = datetime.now().strftime("%H:%M:%S")

    def bloqueia(self, window, key, *args):
        if key in [27, 82]: # voltar e quadrado
            return True
        return False

    def verifica_senha(self):
        if self.ids.senha_input.text == "piramide":
            # Libera temporário - salva liberação até 08:00 do dia seguinte
            app = App.get_running_app()
            app.set_liberacao_temporaria()
            app.desbloquear()
        else:
            self.ids.aviso.text = "Senha incorreta!"
            self.ids.senha_input.text = ""

class TimerApp(App):
    def build(self):
        self.config_file = os.path.join(self.user_data_dir, "config.json")
        self.load_config()
        sm = Builder.load_string(KV)
        # Verifica a cada 10 segundos se deve bloquear
        Clock.schedule_interval(lambda dt: self.check_horario(), 10)
        # Verifica 1 seg depois de abrir (pra caso reiniciou de madrugada)
        Clock.schedule_once(lambda dt: self.check_horario(), 1)
        # Tenta iniciar o serviço de segundo plano
        self.start_service()
        return sm

    def load_config(self):
        try:
            with open(self.config_file, 'r') as f:
                self.config_data = json.load(f)
        except:
            self.config_data = {"liberado_ate": 0}

    def save_config(self):
        with open(self.config_file, 'w') as f:
            json.dump(self.config_data, f)

    def set_liberacao_temporaria(self):
        # Libera até amanhã 08:00
        amanha_8 = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
        if datetime.now().hour >= 8:
            from datetime import timedelta
            amanha_8 += timedelta(days=1)
        self.config_data["liberado_ate"] = amanha_8.timestamp()
        self.save_config()

    def check_horario(self):
        agora = datetime.now()
        hora = agora.hour
        
        # Se tem liberação temporária por senha
        if self.config_data.get("liberado_ate", 0) > agora.timestamp():
            return # fica liberado

        # Regra: liberado das 08:00 até 22:59. 23:00 até 07:59 bloqueado
        deve_bloquear = hora >= 23 or hora < 8

        if deve_bloquear and self.root.current != 'bloqueio':
            self.bloquear()
        elif not deve_bloquear and self.root.current == 'bloqueio':
            # Só desbloqueia sozinho se não tiver bloqueio manual
            if self.config_data.get("liberado_ate", 0) == 0:
                self.desbloquear()

    def bloquear(self):
        self.root.current = 'bloqueio'
        Window.raise_window()
        Window.fullscreen = 'auto'

    def desbloquear(self):
        if self.root.current == 'bloqueio':
            self.root.current = 'principal'
            Window.fullscreen = False

    def start_service(self):
        try:
            PythonService = autoclass('org.kivy.android.PythonService')
            service = PythonService.mService
            Intent = autoclass('android.content.Intent')
            Context = autoclass('android.content.Context')
            # Já tá rodando via foreground, só garante
        except:
            pass

    def on_pause(self):
        if self.root.current == 'bloqueio':
            return True # não deixa pausar quando bloqueado
        return True

    def on_resume(self):
        Clock.schedule_once(lambda dt: self.check_horario(), 0.5)
        if self.root.current == 'bloqueio':
            Window.fullscreen = 'auto'
            Window.raise_window()

TimerApp().run()
