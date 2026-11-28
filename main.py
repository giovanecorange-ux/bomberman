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
TEMPO_CARENCIA = 180  # 3 minutos em segundos

SITES_PORNO = [
    "pornhub.com", "xvideos.com", "xnxx.com", "redtube.com",
    "youporn.com", "brazzers.com", "onlyfans.com", "chaturbate.com",
    "xhamster.com", "porn.com", "sex.com", "erome.com"
]

try:
    from jnius import autoclass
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
        "fim": "18:30",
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
            Boolean = autoclass('java.lang.Boolean')
            method = conn.getClass().getMethod("setMobileDataEnabled", Boolean.TYPE)
            method.invoke(conn, Boolean(ativar))
        except Exception as e:
            print("Dados moveis:", e)
    except Exception as e:
        print("Erro dados moveis:", e)

def set_internet(ativar):
    set_wifi(ativar)
    set_dados_moveis(ativar)

def pedir_admin():
    if not ANDROID: return False
    try:
        activity = PythonActivity.mActivity
        ComponentName = autoclass('android.content.ComponentName')
        Intent = autoclass('android.content.Intent')
        comp = ComponentName(activity, "org.timeruser.TimerAdminReceiver")
        dpm = activity.getSystemService(Context.DEVICE_POLICY_SERVICE)
        if not dpm.isAdminActive(comp):
            intent = Intent("android.app.action.ADD_DEVICE_ADMIN")
            intent.putExtra("android.app.extra.DEVICE_ADMIN", comp)
            intent.putExtra("android.app.extra.ADD_EXPLANATION", "Timer User precisa ser Administrador para nao ser desinstalado sem senha")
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
        ComponentName = autoclass('android.content.ComponentName')
        comp = ComponentName(activity, "org.timeruser.TimerAdminReceiver")
        dpm = activity.getSystemService(Context.DEVICE_POLICY_SERVICE)
        return dpm.isAdminActive(comp)
    except:
        return False

def tentar_remover_admin_com_senha(senha_digitada, callback):
    if senha_digitada.strip().lower() != SENHA_MESTRE:
        return False
    if not ANDROID: return True
    try:
        activity = PythonActivity.mActivity
        ComponentName = autoclass('android.content.ComponentName')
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
        intent.addFlags(0x10000000 | 0x20000000 | 0x00080000) # NEW_TASK | SINGLE_TOP | REORDER_TO_FRONT
        activity.startActivity(intent)
    except Exception as e:
        print("Erro voltar:", e)

class TelaConfig(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.config = carregar_config()
        lay = BoxLayout(orientation='vertical', padding=20, spacing=12)
        lay.add_widget(Label(text="Timer User", font_size='32sp', bold=True, color=(0.2,0.8,1,1), size_hint_y=0.12))
        self.lbl_admin = Label(text="", color=(1,0.5,0,1), size_hint_y=0.08)
        lay.add_widget(self.lbl_admin)
        lay.add_widget(Label(text="Horario de permissao de uso:", bold=True, size_hint_y=0.07))
        horarios = BoxLayout(size_hint_y=0.11, spacing=10)
        self.txt_inicio = TextInput(text=self.config["inicio"], multiline=False, halign='center', font_size='20sp')
        self.txt_fim = TextInput(text=self.config["fim"], multiline=False, halign='center', font_size='20sp')
        horarios.add_widget(Label(text="Inicio:"))
        horarios.add_widget(self.txt_inicio)
        horarios.add_widget(Label(text="Fim:"))
        horarios.add_widget(self.txt_fim)
        lay.add_widget(horarios)
        lay.add_widget(Label(text="Permissoes:", bold=True, size_hint_y=0.07))
        self.add_permissao(lay, "Desativar Internet (WiFi + Dados) fora do horario", "internet")
        self.add_permissao(lay, "Bloquear tela. (Mostra Tela de Bloqueio Sleep)", "bloqueio_tela")
        self.add_permissao(lay, "Bloquear sites porno", "bloquear_porno")
        self.add_permissao(lay, "Proteger desinstalacao com senha piramide", "proteger_desinstalar")
        btn_admin = Button(text="ATIVAR PROTECAO ANTI-DESINSTALAR", background_color=(0.9,0.5,0,1), size_hint_y=0.12, bold=True)
        btn_admin.bind(on_release=self.ativar_protecao)
        lay.add_widget(btn_admin)
        btn_salvar = Button(text="SALVAR CONFIGURACAO", background_color=(0.15,0.75,0.25,1), size_hint_y=0.13, bold=True)
        btn_salvar.bind(on_release=self.salvar)
        lay.add_widget(btn_salvar)
        self.add_widget(lay)
        self.atualizar_status_admin()

    def atualizar_status_admin(self):
        if is_admin_ativo():
            self.lbl_admin.text = "Protegido: so desinstala com senha piramide"
            self.lbl_admin.color = (0.2,0.9,0.2,1)
        else:
            self.lbl_admin.text = "NAO PROTEGIDO: clique em ATIVAR PROTECAO"
            self.lbl_admin.color = (1,0.5,0,1)

    def ativar_protecao(self, *a):
        if is_admin_ativo():
            self.pedir_senha_para_desativar()
        else:
            pedir_admin()
            Clock.schedule_once(lambda dt: self.atualizar_status_admin(), 2)

    def pedir_senha_para_desativar(self):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text="Digite senha para desativar protecao:"))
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
        # Se salvou dentro da carencia, reseta o bloqueio
        self.manager.verificar_horario(forcar=True)

class TelaSleep(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.segundos_restantes = TEMPO_CARENCIA
        self.evento_carencia = None
        lay = BoxLayout(orientation='vertical', padding=30, spacing=15)
        lay.add_widget(Label(text="Telefone esta em horario de dormir", font_size='24sp', bold=True, color=(1,1,1,1), size_hint_y=0.25))
        self.lbl_carencia = Label(text="Voce tem 3:00 para ajustar as configuracoes", font_size='16sp', color=(1,1,0,1), size_hint_y=0.1)
        lay.add_widget(self.lbl_carencia)
        lay.add_widget(Label(text="Digite a senha do Monitor para desbloquear:", font_size='16sp', size_hint_y=0.1))
        self.campo_senha = TextInput(hint_text="Digite a senha...", password=True, multiline=False, size_hint_y=0.12, font_size='20sp', background_color=(1,1,1,1), foreground_color=(0,0,0,1))
        self.campo_senha.bind(on_text_validate=self.checar_senha)
        lay.add_widget(self.campo_senha)
        self.lbl_erro = Label(text="", color=(1,0.3,0.3,1), size_hint_y=0.08)
        lay.add_widget(self.lbl_erro)
        btn_monitor = Button(text="Monitor", size_hint_y=0.12, background_color=(0.3,0.3,0.3,1))
        btn_monitor.bind(on_release=self.checar_senha)
        lay.add_widget(btn_monitor)
        # Botao que so existe durante a carencia
        self.btn_editar = Button(text="EDITAR CONFIGURACAO (3 MIN)", size_hint_y=0.15, background_color=(0,0.6,1,1))
        self.btn_editar.bind(on_release=self.ir_para_config)
        lay.add_widget(self.btn_editar)
        self.add_widget(lay)

    def on_enter(self):
        # Entrou na tela de bloqueio, inicia carencia de 3 min
        self.segundos_restantes = TEMPO_CARENCIA
        self.btn_editar.disabled = False
        self.btn_editar.opacity = 1
        self.lbl_carencia.text = "Voce tem 3:00 para ajustar as configuracoes"
        if self.evento_carencia:
            self.evento_carencia.cancel()
        self.evento_carencia = Clock.schedule_interval(self.contar_carencia, 1)

    def on_leave(self):
        if self.evento_carencia:
            self.evento_carencia.cancel()

    def contar_carencia(self, dt):
        self.segundos_restantes -= 1
        if self.segundos_restantes > 0:
            m = self.segundos_restantes // 60
            s = self.segundos_restantes % 60
            self.lbl_carencia.text = f"Voce tem {m}:{s:02d} para ajustar as configuracoes"
        else:
            # Acabou carencia -> trava total
            self.lbl_carencia.text = "BLOQUEADO - So com senha"
            self.lbl_carencia.color = (1,0.2,0.2,1)
            self.btn_editar.disabled = True
            self.btn_editar.opacity = 0
            if self.evento_carencia:
                self.evento_carencia.cancel()
            # Forca voltar pra frente sem parar
            Clock.schedule_interval(lambda dt: voltar_para_frente(), 1)

    def ir_para_config(self, *a):
        # So deixa ir se ainda esta na carencia
        if self.segundos_restantes > 0:
            self.manager.current = "config"
        else:
            self.lbl_erro.text = "Tempo de ajuste acabou! Use a senha."

    def checar_senha(self, *a):
        if self.campo_senha.text.strip().lower() == SENHA_MESTRE:
            self.campo_senha.text = ""
            self.lbl_erro.text = ""
            if self.evento_carencia:
                self.evento_carencia.cancel()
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
        Clock.schedule_once(lambda dt: self.verificar_horario(), 0.5)
        Clock.schedule_interval(lambda dt: self.verificar_horario(), 5)

    def verificar_horario(self, forcar=False):
        cfg = carregar_config()
        if not cfg.get("bloqueio_tela"): 
            # Se desmarcou a caixinha de bloqueio, volta pra config e nao trava
            if self.current == "sleep":
                self.current = "config"
            return
        try:
            agora = datetime.now().strftime("%H:%M")
            fora_horario = not (cfg["inicio"] <= agora <= cfg["fim"])
            if fora_horario:
                if cfg.get("internet"):
                    set_internet(False)
                if self.current != "sleep":
                    self.current = "sleep"
                # Se ja esta na tela de bloqueio e acabou a carencia, forca ficar na frente
                tela_sleep = self.get_screen("sleep")
                if tela_sleep.segundos_restantes <= 0:
                    voltar_para_frente()
            else:
                if cfg.get("internet"):
                    set_internet(True)
                if self.current == "sleep":
                    self.current = "config"
        except Exception as e:
            print(e)

class TimerUserApp(App):
    def build(self):
        return Gerenciador()
    def on_pause(self):
        # NAO DEIXA MINIMIZAR / FECHAR SEM SENHA
        try:
            if self.root and self.root.current == "sleep":
                tela = self.root.get_screen("sleep")
                # Se ja acabou os 3 minutos, nao deixa pausar
                if tela.segundos_restantes <= 0:
                    voltar_para_frente()
                    return True
                # Se ainda esta na carencia, deixa mexer
                return True
        except: pass
        return True
    def on_resume(self):
        if self.root:
            self.root.verificar_horario()
    def on_stop(self):
        # Impede fechar pelo botao voltar quando bloqueado
        try:
            if self.root and self.root.current == "sleep":
                tela = self.root.get_screen("sleep")
                if tela.segundos_restantes <= 0:
                    return True
        except: pass
        return False

if __name__ == "__main__":
    TimerUserApp().run()
