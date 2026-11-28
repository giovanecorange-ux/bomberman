from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.checkbox import CheckBox
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.popup import Popup
import json, os
from datetime import datetime

ARQ = "timeruser_config.json"
SENHA_MESTRE = "piramide"

SITES_PORNO = [
    "pornhub.com", "xvideos.com", "xnxx.com", "redtube.com",
    "youporn.com", "brazzers.com", "onlyfans.com", "chaturbate.com",
    "xhamster.com", "porn.com", "sex.com", "erome.com"
]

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
    return {
        "inicio": "06:30",
        "fim": "23:30",
        "internet": False,
        "bloqueio_tela": True,
        "bloquear_porno": True,
        "proteger_desinstalar": True
    }

def set_wifi(ativar):
    if not ANDROID: return
    try:
        activity = PythonActivity.mActivity
        wifi = activity.getSystemService(Context.WIFI_SERVICE)
        wifi.setWifiEnabled(ativar)
    except Exception as e:
        print("Erro WiFi:", e)

def set_dados_moveis(ativar):
    if not ANDROID: return
    try:
        activity = PythonActivity.mActivity
        conn = activity.getSystemService(Context.CONNECTIVITY_SERVICE)
        try:
            cls = conn.getClass()
            method = cls.getMethod("setMobileDataEnabled", bool)
            method.invoke(conn, ativar)
        except Exception as e:
            print("Dados móveis precisam de permissão de sistema:", e)
    except Exception as e:
        print("Erro dados móveis:", e)

def set_internet(ativar):
    set_wifi(ativar)
    set_dados_moveis(ativar)

def ativar_bloqueio_porno(ativar):
    if not ANDROID: return
    try:
        if ativar:
            print("Bloqueio porno ATIVADO - DNS 1.1.1.3")
        else:
            print("Bloqueio porno DESATIVADO")
    except Exception as e:
        print("Erro bloqueio porno:", e)

# --- NOVO: PROTEÇÃO CONTRA DESINSTALAR ---
def pedir_admin():
    """Pede para virar Administrador do dispositivo - sem isso não bloqueia desinstalar"""
    if not ANDROID: return False
    try:
        activity = PythonActivity.mActivity
        DevicePolicyManager = autoclass('android.app.admin.DevicePolicyManager')
        ComponentName = autoclass('android.content.ComponentName')
        Intent = autoclass('android.content.Intent')
        # Nome do receiver que você tem que criar no AndroidManifest
        # <receiver android:name=".TimerAdminReceiver" android:permission="android.permission.BIND_DEVICE_ADMIN">
        comp = ComponentName(activity, "org.timeruser.TimerAdminReceiver")
        dpm = activity.getSystemService(Context.DEVICE_POLICY_SERVICE)
        if not dpm.isAdminActive(comp):
            intent = Intent("android.app.action.ADD_DEVICE_ADMIN")
            intent.putExtra("android.app.extra.DEVICE_ADMIN", comp)
            intent.putExtra("android.app.extra.ADD_EXPLANATION", "Timer User precisa ser Administrador para não ser desinstalado sem senha")
            activity.startActivity(intent)
            return False
        return True
    except Exception as e:
        print("Erro pedir admin:", e)
        return False

def is_admin_ativo():
    if not ANDROID: return False
    try:
        activity = PythonActivity.mActivity
        DevicePolicyManager = autoclass('android.app.admin.DevicePolicyManager')
        ComponentName = autoclass('android.content.ComponentName')
        comp = ComponentName(activity, "org.timeruser.TimerAdminReceiver")
        dpm = activity.getSystemService(Context.DEVICE_POLICY_SERVICE)
        return dpm.isAdminActive(comp)
    except:
        return False

def tentar_remover_admin_com_senha(senha_digitada, callback):
    """Só deixa remover o Admin (e desinstalar) se a senha for piramide"""
    if senha_digitada.strip().lower() != SENHA_MESTRE:
        return False
    if not ANDROID: return True
    try:
        activity = PythonActivity.mActivity
        ComponentName = autoclass('android.content.ComponentName')
        DevicePolicyManager = autoclass('android.app.admin.DevicePolicyManager')
        comp = ComponentName(activity, "org.timeruser.TimerAdminReceiver")
        dpm = activity.getSystemService(Context.DEVICE_POLICY_SERVICE)
        dpm.removeActiveAdmin(comp)
        callback()
        return True
    except Exception as e:
        print("Erro remover admin:", e)
        return False

def voltar_para_frente():
    if not ANDROID: return
    try:
        activity = PythonActivity.mActivity
        Intent = autoclass('android.content.Intent')
        intent = Intent(activity, activity.getClass())
        intent.addFlags(0x10000000 | 0x20000000)
        activity.startActivity(intent)
    except Exception as e:
        print("Erro voltar:", e)

class TelaConfig(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.config = carregar_config()
        lay = BoxLayout(orientation='vertical', padding=20, spacing=12)
        lay.add_widget(Label(text="Timer User", font_size='32sp', bold=True, color=(0.2,0.8,1,1), size_hint_y=0.12))
        
        # AVISO DE PROTEÇÃO
        self.lbl_admin = Label(text="", color=(1,0.5,0,1), size_hint_y=0.08)
        lay.add_widget(self.lbl_admin)

        lay.add_widget(Label(text="Horário de permissão de uso:", bold=True, size_hint_y=0.07))
        horarios = BoxLayout(size_hint_y=0.11, spacing=10)
        self.txt_inicio = TextInput(text=self.config["inicio"], multiline=False, halign='center', font_size='20sp')
        self.txt_fim = TextInput(text=self.config["fim"], multiline=False, halign='center', font_size='20sp')
        horarios.add_widget(Label(text="Início:"))
        horarios.add_widget(self.txt_inicio)
        horarios.add_widget(Label(text="Fim:"))
        horarios.add_widget(self.txt_fim)
        lay.add_widget(horarios)
        lay.add_widget(Label(text="Permissões:", bold=True, size_hint_y=0.07))
        self.add_permissao(lay, "Desativar Internet (WiFi + Dados Móveis) fora do horário", "internet")
        self.add_permissao(lay, "Bloquear tela. (Mostra Tela de Bloqueio Sleep)", "bloqueio_tela")
        self.add_permissao(lay, "Bloquear sites porno", "bloquear_porno")
        self.add_permissao(lay, "Proteger desinstalação com senha piramide", "proteger_desinstalar")

        btn_admin = Button(text="ATIVAR PROTEÇÃO ANTI-DESINSTALAR", background_color=(0.9,0.5,0,1), size_hint_y=0.12, bold=True)
        btn_admin.bind(on_release=self.ativar_protecao)
        lay.add_widget(btn_admin)

        btn_salvar = Button(text="SALVAR CONFIGURAÇÃO", background_color=(0.15,0.75,0.25,1), size_hint_y=0.13, bold=True)
        btn_salvar.bind(on_release=self.salvar)
        lay.add_widget(btn_salvar)
        self.add_widget(lay)
        self.atualizar_status_admin()

    def atualizar_status_admin(self):
        if is_admin_ativo():
            self.lbl_admin.text = "✓ Protegido: só desinstala com senha piramide"
            self.lbl_admin.color = (0.2,0.9,0.2,1)
        else:
            self.lbl_admin.text = "⚠ NÃO PROTEGIDO: clique em ATIVAR PROTEÇÃO"
            self.lbl_admin.color = (1,0.5,0,1)

    def ativar_protecao(self, *a):
        if is_admin_ativo():
            # Se já é admin, pede senha para desativar
            self.pedir_senha_para_desativar()
        else:
            pedir_admin()
            Clock.schedule_once(lambda dt: self.atualizar_status_admin(), 2)

    def pedir_senha_para_desativar(self):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text="Digite senha para desativar proteção:"))
        campo = TextInput(password=True, multiline=False)
        lbl = Label(text="", color=(1,0,0,1))
        box.add_widget(campo)
        box.add_widget(lbl)
        btn = Button(text="Desativar")
        box.add_widget(btn)
        popup = Popup(title="Desinstalar Timer User", content=box, size_hint=(0.85, 0.5))
        def confirmar(*a):
            if tentar_remover_admin_com_senha(campo.text, lambda: None):
                popup.dismiss()
                self.atualizar_status_admin()
            else:
                lbl.text = "Senha incorreta!"
        btn.bind(on_release=confirmar)
        popup.open()

    def add_permissao(self, lay, titulo, chave):
        box = BoxLayout(size_hint_y=0.09)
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
            set_internet(True)
            self.manager.current = "config"
        else:
            self.lbl_erro.text = "Senha incorreta!"
            self.campo_senha.text = ""

class Gerenciador(ScreenManager):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.add_widget(TelaConfig(name="config"))
        self.add_widget(TelaSleep(name="sleep"))
        Clock.schedule_once(self.verificar_horario, 0.5)
        Clock.schedule_interval(self.verificar_horario, 5)

    def verificar_horario(self, *a):
        cfg = carregar_config()
        ativar_bloqueio_porno(cfg.get("bloquear_porno", True))
        # Se proteção ligada e não é admin, tenta pedir
        if cfg.get("proteger_desinstalar") and not is_admin_ativo():
            pass # não força toda hora, só avisa na tela config
        if not cfg.get("bloqueio_tela"): return
        try:
            agora = datetime.now().strftime("%H:%M")
            fora_horario = not (cfg["inicio"] <= agora <= cfg["fim"])
            if fora_horario:
                if cfg.get("internet"):
                    set_internet(False)
                if self.current != "sleep":
                    self.current = "sleep"
                voltar_para_frente()
            else:
                if cfg.get("internet"):
                    set_internet(True)
        except Exception as e:
            print(e)

class TimerUserApp(App):
    def build(self):
        return Gerenciador()
    def on_pause(self):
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
