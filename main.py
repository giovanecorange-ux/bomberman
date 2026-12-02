from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.lang import Builder

KV = '''
ScreenManager:
    PrincipalScreen:
    BloqueioScreen:

<PrincipalScreen>:
    name: 'principal'
    BoxLayout:
        orientation: 'vertical'
        Label:
            text: 'App Normal'
        Button:
            text: 'TESTAR BLOQUEIO'
            on_release: app.bloquear()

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
            text: 'Dispositivo bloqueado'
        TextInput:
            id: senha_input
            hint_text: 'Digite a senha'
            password: True
            multiline: False
            size_hint_y: None
            height: 50
            on_text_validate: root.verifica_senha()
        Button:
            text: 'DESBLOQUEAR'
            size_hint_y: None
            height: 50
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
        # 1. Trava voltar e quadrado
        Window.bind(on_keyboard=self.bloqueia_teclas)
        # 2. Fullscreen pra esconder barra
        Window.fullscreen = 'auto'
        Window.borderless = True
        self.ids.senha_input.text = ""
        self.ids.aviso.text = ""

    def on_leave(self):
        Window.unbind(on_keyboard=self.bloqueia_teclas)
        Window.fullscreen = False
        Window.borderless = False

    def bloqueia_teclas(self, window, key, scancode, codepoint, modifier):
        # 27 = voltar, 82 = quadrado / recentes
        if key in [27, 82]:
            return True
        return False

    def verifica_senha(self):
        if self.ids.senha_input.text == "piramide":
            self.manager.current = 'principal'
        else:
            self.ids.aviso.text = "Senha incorreta!"
            self.ids.senha_input.text = ""

class TimerApp(App):
    def build(self):
        return Builder.load_string(KV)

    def bloquear(self):
        # Chama quando for hora de dormir
        self.root.current = 'bloqueio'
        # Força ficar na frente
        Window.raise_window()
        Window.request_keyboard()

    def on_pause(self):
        # Se tentar minimizar na tela de bloqueio, volta
        if self.root.current == 'bloqueio':
            return True # impede pausar
        return True

    def on_resume(self):
        # Se tava bloqueado e voltou, trava de novo
        if self.root.current == 'bloqueio':
            Window.fullscreen = 'auto'
            Window.raise_window()

TimerApp().run()
