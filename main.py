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
import json, os, sys
from datetime import datetime, timedelta

# --- CORRIGIDO: USA PASTA CERTA QUE O SERVIÇO TAMBÉM LÊ ---
try:
    from android.storage import app_storage_path
    PASTA = app_storage_path()
except:
    PASTA = os.getcwd()
ARQ = os.path.join(PASTA, "timeruser_config.json")

SENHA_MESTRE = "piramide"

def salvar(d):
    with open(ARQ, "w") as f: json.dump(d, f)

def carregar():
    if os.path.exists(ARQ):
        try:
            with open(ARQ, "r") as f: return json.load(f)
        except: pass
    return {"inicio": "06:30", "fim": "23:30", "internet": True, "aviso": True, "ativo": False, "bloqueio_tela": True, "setup_concluido": False}

def is_fora_horario(inicio, fim, agora):
    if inicio <= fim:
        return not (inicio <= agora <= fim)
    else:
        return not (agora >= inicio or agora <= fim)

try:
    from jnius import autoclass
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    Context = autoclass('android.content.Context')
    Intent = autoclass('android.content.Intent')
    Settings = autoclass('android.provider.Settings')
    Uri = autoclass('android.net.Uri')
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

def is_ignoring_battery():
    if not ANDROID: return True
    try:
        context = PythonActivity.mActivity
        pm = context.getSystemService(Context.POWER_SERVICE)
        return pm.isIgnoringBatteryOptimizations(context.getPackageName())
    except:
        return False

def pedir_bateria_irrestrita():
    if not ANDROID: return
    try:
        context = PythonActivity.mActivity
        intent = Intent()
        intent.setAction(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS)
        intent.setData(Uri.parse(f"package:{context.getPackageName()}"))
        context.startActivity(intent)
    except:
        try:
            context = PythonActivity.mActivity
            intent2 = Intent()
            intent2.setAction(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)
            context.startActivity(intent2)
        except:
            pass

def iniciar_servico():
    if not ANDROID: return
    try:
        activity = PythonActivity.mActivity
        intent = Intent(activity, autoclass('org.kivy.android.PythonService'))
        intent.putExtra("serviceEntrypoint", "service/main.py")
        intent.putExtra("androidArgument", "")
        activity.startForegroundService(intent)
        print("Serviço iniciado")
    except Exception as e:
        print(f"Erro serviço: {e}")

# --- TELA 1: CONFIG ---
class TelaConfig(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        cfg = carregar()
        self.ja_autenticado = False
        root = BoxLayout(orientation='vertical', padding=10, spacing=5)
        topo = BoxLayout(orientation='vertical', size_hint_y=None, height=85, spacing=2)
        topo.add_widget(Label(text="Corange Software", font_size='24sp', bold=True, color=(1,0.5,0,1), size_hint_y=None, height=40, halign='center'))
        topo.add_widget(Label(text="Whatsapp/Pix 51993359782", font_size='14sp', bold=True, color=(0.2,1,0.2,1), size_hint_y=None, height=25, halign='center'))
        root.add_widget(topo)
        self.btn_bateria = Button(text="🔋 CLIQUE AQUI: Ativar em 2º plano", background_color=(1,0.3,0.3,1), size_hint_y=None, height=55, bold=True)
        self.btn_bateria.bind(on_release=lambda x: self.ativar_bateria())
        root.add_widget(self.btn_bateria)
        Clock.schedule_once(lambda dt: self.checar_bateria(), 1)
        root.add_widget(Label(size_hint_y=0.25))
        centro = BoxLayout(orientation='vertical', spacing=12, padding=[20,0,20,0], size_hint_y=None)
        centro.bind(minimum_height=centro.setter('height'))
        centro.add_widget(Label(text="Timer User", font_size='32sp', bold=True, size_hint_y=None, height=50))
        centro.add_widget(Label(text="Faixa de tempo permitida:", bold=True, size_hint_y=None, height=30))
        horarios = BoxLayout(size_hint_y=None, height=50, spacing=10)
        self.txt_inicio = TextInput(text=cfg.get("inicio","06:30"), multiline=False, halign='center', font_size='18sp', size_hint_x=0.35)
        self.txt_fim = TextInput(text=cfg.get("fim","23:30"), multiline=False, halign='center', font_size='18sp', size_hint_x=0.35)
        horarios.add_widget(Label(text="Inicio:", size_hint_x=0.2))
        horarios.add_widget(self.txt_inicio)
        horarios.add_widget(Label(text="Fim:", size_hint_x=0.2))
        horarios.add_widget(self.txt_fim)
        centro.add_widget(horarios)
        centro.add_widget(Label(text="Ex: Inicio 07:00  Fim 13:00 = liberado das 7h às 13h", font_size='11sp', color=(0.8,0.8,0.8,1), size_hint_y=None, height=20))
        box1 = BoxLayout(size_hint_y=None, height=40)
        self.chk_internet = CheckBox(active=cfg.get("internet", True), size_hint_x=0.2)
        box1.add_widget(self.chk_internet)
        box1.add_widget(Label(text="Desabilitar Internet no bloqueio"))
        centro.add_widget(box1)
        box2 = BoxLayout(size_hint_y=None, height=40)
        self.chk_aviso = CheckBox(active=cfg.get("aviso", True), size_hint_x=0.2)
        box2.add_widget(self.chk_aviso)
        box2.add_widget(Label(text="Mostrar tela 'Hora de dormir!'"))
        centro.add_widget(box2)
        btn = Button(text="SALVAR E INICIAR", background_color=(0.15,0.6,0.15,1), size_hint_y=None, height=60, bold=True)
        btn.bind(on_release=self.iniciar)
        centro.add_widget(btn)
        btn2 = Button(text="Alterar faixa de tempo", background_color=(0.2,0.5,0.8,1), size_hint_y=None, height=50)
        btn2.bind(on_release=self.pedir_senha)
        centro.add_widget(btn2)
        root.add_widget(centro)
        root.add_widget(Label(size_hint_y=0.35))
        self.add_widget(root)

    def checar_bateria(self, *a):
        if is_ignoring_battery():
            self.btn_bateria.text = "✅ 2º plano ATIVADO - Timer não vai fechar"
            self.btn_bateria.background_color = (0.2,0.8,0.2,1)
        else:
            self.btn_bateria.text = "🔋 CLIQUE AQUI: Ativar em 2º plano"
            self.btn_bateria.background_color = (1,0.3,0.3,1)

    def ativar_bateria(self, *a):
        pedir_bateria_irrestrita()
        Clock.schedule_once(lambda dt: self.checar_bateria(), 2)

    def iniciar(self, *a):
        salvar({
            "inicio": self.txt_inicio.text.strip() or "06:30",
            "fim": self.txt_fim.text.strip() or "23:30",
            "internet": self.chk_internet.active,
            "aviso": self.chk_aviso.active,
            "ativo": True,
            "bloqueio_tela": True,
            "setup_concluido": True
        })
        iniciar_servico()
        self.manager.verificar_horario()

    def pedir_senha(self, *a):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text="Digite a senha dos pais para alterar a faixa:"))
        campo = TextInput(password=True, multiline=False)
        lbl = Label(text="", color=(1,0,0,1))
        box.add_widget(campo); box.add_widget(lbl)
        btn = Button(text="Entrar"); box.add_widget(btn)
        popup = Popup(title="Senha dos pais", content=box, size_hint=(0.85,0.5), auto_dismiss=False)
        def confirmar(*a):
            if campo.text.strip().lower() == "piramide":
                popup.dismiss()
                self.ja_autenticado = True
                cfg = carregar()
                self.txt_inicio.text = cfg.get("inicio","06:30")
                self.txt_fim.text = cfg.get("fim","23:30")
            else:
                lbl.text = "Senha incorreta!"
        btn.bind(on_release=confirmar)
        popup.open()

    def on_enter(self):
        self.checar_bateria()

# --- TELA 2: BLOQUEIO - AGORA NÃO DEIXA FECHAR ---
class TelaSleep(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.tempo = 300
        self.ev1 = None; self.ev2 = None
        lay = BoxLayout(orientation='vertical', padding=30, spacing=15)
        self.lbl = Label(text="Hora de dormir!\nDesligando em 5:00", font_size='22sp', bold=True)
        self.campo = TextInput(hint_text="Senha do responsável", password=True, multiline=False, background_color=(0.2,0.2,0.2,1), foreground_color=(1,1,1,1))
        self.campo.bind(on_text_validate=self.checar)
        self.erro = Label(text="", color=(1,0,0,1))
        btn = Button(text="Desbloquear", background_color=(0.2,0.5,0.8,1))
        btn.bind(on_release=self.checar)
        lay.add_widget(self.lbl); lay.add_widget(self.campo); lay.add_widget(self.erro); lay.add_widget(btn)
        self.add_widget(lay)

    def on_enter(self):
        cfg = carregar()
        if not cfg.get("aviso", True):
            self.lbl.text = "DISPOSITIVO BLOQUEADO"
        if cfg.get("internet"): set_internet(False)
        self.tempo = 300
        self.campo.text = ""; self.erro.text = ""
        if self.ev1: self.ev1.cancel()
        # CORRIGIDO: 0.3s em vez de 0.5s - traz pra frente mais rápido
        self.ev1 = Clock.schedule_interval(lambda dt: voltar_para_frente(), 0.3)
        if self.ev2: self.ev2.cancel()
        self.ev2 = Clock.schedule_interval(self.contagem, 1)
        # Trava tela ligada
        try:
            if ANDROID:
                a = PythonActivity.mActivity
                a.getWindow().addFlags(128) # FLAG_KEEP_SCREEN_ON
        except: pass

    def on_leave(self):
        if self.ev1: self.ev1.cancel()
        if self.ev2: self.ev2.cancel()

    def contagem(self, dt):
        self.tempo -= 1
        m, s = self.tempo // 60, self.tempo % 60
        self.lbl.text = f"Hora de dormir!\nDesligando em {m}:{s:02d}"
        if self.tempo <= 0:
            Window.clearcolor = (0,0,0,1)
            # Mantém bloqueado mesmo depois de 5 min, não libera sozinho
            self.lbl.text = "DISPOSITIVO BLOQUEADO\nDigite a senha piramide"
            self.tempo = 1 # trava em 0
            return True
        return True

    def checar(self, *a):
        digitada = self.campo.text.strip().lower().replace("â","a").replace("á","a")
        if digitada == "piramide":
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
            self.erro.text = "Senha incorreta!"
            self.campo.text = ""

class Gerenciador(ScreenManager):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.add_widget(TelaConfig(name="config"))
        self.add_widget(TelaSleep(name="sleep"))
        self.current = "config"
        self.liberado_ate = None
        Window.bind(on_keyboard=self.bloquear_voltar)
        Clock.schedule_interval(lambda dt: self.verificar_horario(), 2)
        # CORRIGIDO: Se já tava configurado, já inicia serviço ao abrir app
        cfg = carregar()
        if cfg.get("setup_concluido"):
            Clock.schedule_once(lambda dt: iniciar_servico(), 1)

    def bloquear_voltar(self, window, key, *args):
        # 27 = Voltar, 82 = Menu, 3 = Home (tentativa)
        if key in (27, 82, 3) and self.current == "sleep":
            voltar_para_frente(); return True
        return False

    def verificar_horario(self):
        cfg = carregar()
        if not cfg.get("setup_concluido"): return
        if self.liberado_ate and datetime.now() < self.liberado_ate: return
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
        except: pass

class TimerUserApp(App):
    def build(self):
        try:
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.POST_NOTIFICATIONS])
        except:
            pass
        return Gerenciador()
    def on_pause(self):
        # CORRIGIDO: Se tiver na tela de bloqueio, volta na hora
        if self.root and self.root.current == "sleep":
            Clock.schedule_once(lambda dt: voltar_para_frente(), 0.05)
            # Não deixa o Android pausar de verdade
            return True
        return True
    def on_resume(self):
        # Se voltar e era pra estar bloqueado, volta pro bloqueio
        if self.root:
            self.root.verificar_horario()

if __name__ == "__main__":
    TimerUserApp().run()
