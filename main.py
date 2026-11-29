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

def get_arq():
    try:
        from kivy.app import App
        app = App.get_running_app()
        if app and app.user_data_dir:
            return os.path.join(app.user_data_dir, "timeruser_config.json")
    except:
        pass
    return "timeruser_config.json"

ARQ = get_arq()
SENHA_MESTRE = "piramide"

try:
    from jnius import autoclass
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    Context = autoclass('android.content.Context')
    Settings = autoclass('android.provider.Settings')
    Uri = autoclass('android.net.Uri')
    Intent = autoclass('android.content.Intent')
    PowerManager = autoclass('android.os.PowerManager')
    ANDROID = True
except:
    ANDROID = False

def salvar_config(d):
    try:
        os.makedirs(os.path.dirname(ARQ), exist_ok=True)
    except:
        pass
    with open(ARQ, "w") as f: json.dump(d, f)

def carregar_config():
    if os.path.exists(ARQ):
        try:
            with open(ARQ, "r") as f: return json.load(f)
        except: pass
    return {"inicio": "06:30","fim": "23:30","internet": True,"bloqueio_tela": True,"bloquear_porno": True,"proteger_desinstalar": True, "setup_concluido": False}

def is_fora_horario(inicio, fim, agora):
    if inicio <= fim:
        return not (inicio <= agora <= fim)
    else:
        return not (agora >= inicio or agora <= fim)

def is_overlay_ativo():
    if not ANDROID: return False
    try:
        return Settings.canDrawOverlays(PythonActivity.mActivity)
    except: return False

def is_acessibilidade_ativa():
    if not ANDROID: return False
    try:
        content = PythonActivity.mActivity.getContentResolver()
        enabled = Settings.Secure.getString(content, "enabled_accessibility_services")
        return enabled is not None and "timeruser" in enabled.lower()
    except: return False

def is_bateria_ok():
    if not ANDROID: return False
    try:
        pm = PythonActivity.mActivity.getSystemService(Context.POWER_SERVICE)
        return pm.isIgnoringBatteryOptimizations(PythonActivity.mActivity.getPackageName())
    except: return False

def abrir_overlay():
    if not ANDROID: return
    activity = PythonActivity.mActivity
    intent = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:" + activity.getPackageName()))
    activity.startActivity(intent)

def abrir_acessibilidade():
    if not ANDROID: return
    PythonActivity.mActivity.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))

def abrir_bateria():
    if not ANDROID: return
    activity = PythonActivity.mActivity
    intent = Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, Uri.parse("package:" + activity.getPackageName()))
    activity.startActivity(intent)

def set_internet(ativar):
    if not ANDROID: return
    try:
        wifi = PythonActivity.mActivity.getSystemService(Context.WIFI_SERVICE)
        wifi.setWifiEnabled(ativar)
    except: pass

def pedir_admin():
    if not ANDROID: return False
    try:
        activity = PythonActivity.mActivity
        ComponentName = autoclass('android.content.ComponentName')
        comp = ComponentName(activity, "org.timeruser.TimerAdminReceiver")
        dpm = activity.getSystemService(Context.DEVICE_POLICY_SERVICE)
        if not dpm.isAdminActive(comp):
            intent = Intent("android.app.action.ADD_DEVICE_ADMIN")
            intent.putExtra("android.app.extra.DEVICE_ADMIN", comp)
            intent.putExtra("android.app.extra.ADD_EXPLANATION", "Protecao contra desinstalacao - Senha: piramide")
            activity.startActivity(intent)
            return False
        return True
    except: return False

def is_admin_ativo():
    if not ANDROID: return False
    try:
        activity = PythonActivity.mActivity
        ComponentName = autoclass('android.content.ComponentName')
        comp = ComponentName(activity, "org.timeruser.TimerAdminReceiver")
        dpm = activity.getSystemService(Context.DEVICE_POLICY_SERVICE)
        return dpm.isAdminActive(comp)
    except: return False

def voltar_para_frente():
    if not ANDROID: return
    try:
        activity = PythonActivity.mActivity
        intent = Intent(activity, activity.getClass())
        intent.addFlags(0x10000000 | 0x20000000 | 0x00080000 | 0x00000002)
        activity.startActivity(intent)
        activity.moveTaskToFront(activity.getTaskId(), 0)
    except: pass

class TelaSetup(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = BoxLayout(orientation='vertical', padding=20, spacing=12)
        lay.add_widget(Label(text="Corange Software", font_size='11sp', color=(0.6,0.6,0.6,1), size_hint_y=0.05))
        lay.add_widget(Label(text="Ativar Proteção Completa", font_size='22sp', bold=True, size_hint_y=0.12))
        lay.add_widget(Label(text="3 passos obrigatórios", font_size='12sp', color=(1,0.5,0,1), size_hint_y=0.08))
        self.lbl1 = Label(text="PASSO 1 - Travar tela + Anti-desinstalar\nStatus: NÃO PERMITIDO", size_hint_y=0.15)
        btn1 = Button(text="ATIVAR AGORA - PASSO 1", background_color=(0.2,0.5,0.8,1), size_hint_y=0.12)
        btn1.bind(on_release=lambda x: (abrir_overlay(), pedir_admin()))
        lay.add_widget(self.lbl1); lay.add_widget(btn1)
        self.lbl2 = Label(text="PASSO 2 - Bloquear sites porno\nStatus: NÃO PERMITIDA", size_hint_y=0.15)
        btn2 = Button(text="ATIVAR AGORA - PASSO 2", background_color=(0.2,0.5,0.8,1), size_hint_y=0.12)
        btn2.bind(on_release=lambda x: abrir_acessibilidade())
        lay.add_widget(self.lbl2); lay.add_widget(btn2)
        self.lbl3 = Label(text="PASSO 3 - Bateria\nStatus: NÃO OTIMIZADO", size_hint_y=0.15)
        btn3 = Button(text="ATIVAR AGORA - PASSO 3", background_color=(0.2,0.5,0.8,1), size_hint_y=0.12)
        btn3.bind(on_release=lambda x: abrir_bateria())
        lay.add_widget(self.lbl3); lay.add_widget(btn3)
        self.btn_concluir = Button(text="CONCLUIR E SALVAR", background_color=(0.15,0.6,0.15,1), size_hint_y=0.14, bold=True, disabled=True)
        self.btn_concluir.bind(on_release=self.concluir)
        lay.add_widget(self.btn_concluir)
        self.add_widget(lay)
        Clock.schedule_interval(lambda dt: self.verificar(), 1)

    def verificar(self):
        # CORRIGIDO: Passo 1 agora verifica Overlay + Admin
        ok_overlay = is_overlay_ativo()
        ok_admin = is_admin_ativo()
        ok1 = ok_overlay and ok_admin
        ok2 = is_acessibilidade_ativa()
        ok3 = is_bateria_ok()
        self.lbl1.text = f"PASSO 1 - Anti-desinstalar\nOverlay:{'OK' if ok_overlay else 'FALTA'} Admin:{'OK' if ok_admin else 'FALTA'}\nStatus: {'✅ PERMITIDO' if ok1 else '❌ NÃO PERMITIDO'}"
        self.lbl1.color = (0.2,0.9,0.2,1) if ok1 else (1,0.3,0.3,1)
        self.lbl2.text = f"PASSO 2 - Bloquear porno\nStatus: {'✅ PERMITIDA' if ok2 else '❌ NÃO PERMITIDA'}"
        self.lbl2.color = (0.2,0.9,0.2,1) if ok2 else (1,0.3,0.3,1)
        self.lbl3.text = f"PASSO 3 - Bateria\nStatus: {'✅ OTIMIZADO' if ok3 else '❌ NÃO OTIMIZADO'}"
        self.lbl3.color = (0.2,0.9,0.2,1) if ok3 else (1,0.3,0.3,1)
        self.btn_concluir.disabled = not (ok1 and ok2 and ok3)
        if ok1 and ok2 and ok3:
            self.btn_concluir.text = "TUDO PRONTO ✅ CONCLUIR"

    def concluir(self, *a):
        cfg = carregar_config()
        cfg["setup_concluido"] = True
        salvar_config(cfg)
        pedir_admin() # Garante que ativa o anti-desinstalar
        self.manager.current = "config"

class TelaConfig(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.config = carregar_config()
        self.checks = {}
        lay = BoxLayout(orientation='vertical', padding=20, spacing=10)
        lay.add_widget(Label(text="Corange Software", font_size='11sp', color=(0.6,0.6,0.6,1), size_hint_y=0.04))
        lay.add_widget(Label(text="PIX 51993359782", font_size='11sp', color=(0.2,1,0.2,1), bold=True, size_hint_y=0.04))
        lay.add_widget(Label(text="Timer User", font_size='30sp', bold=True, color=(0.2,0.8,1,1), size_hint_y=0.12))
        self.lbl_admin = Label(text="", color=(1,0.5,0,1), size_hint_y=0.07, font_size='12sp')
        lay.add_widget(self.lbl_admin)
        lay.add_widget(Label(text="Horario de permissao de uso:", bold=True, size_hint_y=0.06, font_size='13sp'))
        horarios = BoxLayout(size_hint_y=0.1, spacing=10)
        self.txt_inicio = TextInput(text=self.config["inicio"], multiline=False, halign='center', font_size='18sp')
        self.txt_fim = TextInput(text=self.config["fim"], multiline=False, halign='center', font_size='18sp')
        horarios.add_widget(Label(text="Inicio:", font_size='13sp')); horarios.add_widget(self.txt_inicio)
        horarios.add_widget(Label(text="Fim:", font_size='13sp')); horarios.add_widget(self.txt_fim)
        lay.add_widget(horarios)
        lay.add_widget(Label(text="Permissoes:", bold=True, size_hint_y=0.06, font_size='13sp'))
        self.add_permissao(lay, "Desativar Internet fora do horario", "internet")
        self.add_permissao(lay, "Bloquear tela no horario de dormir", "bloqueio_tela")
        self.add_permissao(lay, "Bloquear sites porno", "bloquear_porno")
        self.add_permissao(lay, "Proteger desinstalacao - pedir senha piramide", "proteger_desinstalar")
        btn_salvar = Button(text="SALVAR CONFIGURACAO", background_color=(0.15,0.6,0.15,1), size_hint_y=0.13, bold=True)
        btn_salvar.bind(on_release=self.salvar); lay.add_widget(btn_salvar)
        btn_setup = Button(text="Rever Configuração de 3 Passos", size_hint_y=0.08)
        btn_setup.bind(on_release=lambda x: setattr(self.manager, 'current', 'setup'))
        lay.add_widget(btn_setup)
        self.add_widget(lay); self.atualizar_status_admin()

    def on_enter(self):
        if not carregar_config().get("setup_concluido", False):
            self.manager.current = "setup"
            return
        self.config = carregar_config()
        self.txt_inicio.text = self.config["inicio"]; self.txt_fim.text = self.config["fim"]
        for chave, chk in self.checks.items():
            chk.active = self.config.get(chave, False)
        self.atualizar_status_admin()
        # Se marcou proteger mas admin não tá ativo, pede de novo
        if self.config.get("proteger_desinstalar") and not is_admin_ativo():
            pedir_admin()

    def atualizar_status_admin(self):
        if is_admin_ativo():
            self.lbl_admin.text = "Protecao anti-desinstalar: ATIVA (senha piramide)"; self.lbl_admin.color = (0.2,0.9,0.2,1)
        else:
            self.lbl_admin.text = "Protecao anti-desinstalar: INATIVA - ative!"; self.lbl_admin.color = (1,0.5,0,1)

    def pedir_senha_para_desativar(self, chk_ref=None):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text="Digite a senha dos pais para desativar:"))
        campo = TextInput(password=True, multiline=False); lbl = Label(text="", color=(1,0,0,1))
        box.add_widget(campo); box.add_widget(lbl)
        btn = Button(text="Confirmar senha"); box.add_widget(btn)
        popup = Popup(title="Senha: piramide", content=box, size_hint=(0.85, 0.5))
        def confirmar(*a):
            if campo.text.strip().lower() == SENHA_MESTRE:
                popup.dismiss()
                if not ANDROID: return
                try:
                    ComponentName = autoclass('android.content.ComponentName')
                    comp = ComponentName(PythonActivity.mActivity, "org.timeruser.TimerAdminReceiver")
                    dpm = PythonActivity.mActivity.getSystemService(Context.DEVICE_POLICY_SERVICE)
                    dpm.removeActiveAdmin(comp)
                    self.atualizar_status_admin()
                    if chk_ref:
                        chk_ref.active = False
                except Exception as e:
                    lbl.text = f"Erro: {e}"
            else:
                lbl.text = "Senha incorreta! É piramide"
                if chk_ref: 
                    # Volta o checkbox pra marcado se errar senha
                    Clock.schedule_once(lambda dt: setattr(chk_ref, 'active', True), 0.1)
        btn.bind(on_release=confirmar); popup.open()

    def add_permissao(self, lay, titulo, chave):
        box = BoxLayout(size_hint_y=0.11)
        chk = CheckBox(active=self.config.get(chave, False), size_hint_x=0.12)
        def ao_mudar(inst, val):
            self.config[chave] = val
            if chave == "proteger_desinstalar" and not val:
                self.pedir_senha_para_desativar(chk)
            if chave == "proteger_desinstalar" and val:
                pedir_admin()
        chk.bind(active=ao_mudar)
        self.checks[chave] = chk
        lbl = Label(text=titulo, halign='left', valign='middle', font_size='12sp', text_size=(Window.width*0.75, None), size_hint_x=0.88)
        box.add_widget(chk); box.add_widget(lbl); lay.add_widget(box)

    def salvar(self, *a):
        self.config["inicio"] = self.txt_inicio.text.strip(); self.config["fim"] = self.txt_fim.text.strip()
        salvar_config(self.config)
        self.manager.verificar_horario(forcar=False)

class TelaSleep(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.evento_travamento = None
        lay = BoxLayout(orientation='vertical', padding=30, spacing=15)
        lay.add_widget(Label(text="Telefone em horario de dormir", font_size='22sp', bold=True, size_hint_y=0.3))
        lay.add_widget(Label(text="DISPOSITIVO BLOQUEADO", font_size='16sp', color=(1,0.2,0.2,1), bold=True, size_hint_y=0.08))
        self.campo_senha = TextInput(hint_text="Digite piramide...", password=True, multiline=False, size_hint_y=0.11, font_size='18sp')
        self.campo_senha.bind(on_text_validate=self.checar_senha); lay.add_widget(self.campo_senha)
        self.lbl_erro = Label(text="", color=(1,0.3,0.3,1), size_hint_y=0.06); lay.add_widget(self.lbl_erro)
        btn = Button(text="Desbloquear com piramide", size_hint_y=0.13, background_color=(0.2,0.5,0.8,1), bold=True)
        btn.bind(on_release=self.checar_senha); lay.add_widget(btn)
        self.add_widget(lay)

    def on_enter(self):
        cfg = carregar_config()
        if cfg.get("internet"): set_internet(False)
        if self.evento_travamento: self.evento_travamento.cancel()
        self.evento_travamento = Clock.schedule_interval(lambda dt: voltar_para_frente(), 0.2)
        self.campo_senha.text = ""; self.lbl_erro.text = ""
        Clock.schedule_once(lambda dt: setattr(self.campo_senha, 'focus', True), 0.3)

    def on_leave(self):
        if self.evento_travamento: self.evento_travamento.cancel()

    def checar_senha(self, *a):
        if self.campo_senha.text.strip().lower() == SENHA_MESTRE:
            self.campo_senha.text = ""; self.lbl_erro.text = ""
            if self.evento_travamento: self.evento_travamento.cancel()
            set_internet(True)
            self.manager.liberado_por_senha_ate = datetime.now() + timedelta(minutes=15)
            self.manager.current = "config"
        else:
            self.lbl_erro.text = "Senha incorreta! É piramide"; self.campo_senha.text = ""

class Gerenciador(ScreenManager):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.add_widget(TelaSetup(name="setup"))
        self.add_widget(TelaConfig(name="config")); self.add_widget(TelaSleep(name="sleep"))
        self.liberado_por_senha_ate = None
        Window.bind(on_keyboard=self.bloquear_voltar)
        cfg = carregar_config()
        self.current = "setup" if not cfg.get("setup_concluido", False) else "config"
        Clock.schedule_once(lambda dt: self.verificar_horario(), 0.5)
        Clock.schedule_interval(lambda dt: self.verificar_horario(), 2)

    def bloquear_voltar(self, window, key, *args):
        if key == 27 or key == 82:
            if self.current == "sleep":
                voltar_para_frente(); return True
            if self.current == "setup":
                return True
        return False

    def verificar_horario(self, forcar=False):
        cfg = carregar_config()
        if not cfg.get("setup_concluido", False):
            return
        if not cfg.get("bloqueio_tela"):
            if self.current == "sleep": self.current = "config"
            return
        if self.liberado_por_senha_ate and datetime.now() < self.liberado_por_senha_ate and not forcar: return
        try:
            agora = datetime.now().strftime("%H:%M")
            fora_horario = is_fora_horario(cfg["inicio"], cfg["fim"], agora)
            if fora_horario:
                if cfg.get("internet"): set_internet(False)
                if self.current != "sleep": self.current = "sleep"
                voltar_para_frente()
            else:
                if cfg.get("internet"): set_internet(True)
                if self.current == "sleep": self.current = "config"
        except Exception as e: print(e)

class TimerUserApp(App):
    def build(self): return Gerenciador()
    def on_start(self):
        if ANDROID:
            try:
                Intent = autoclass('android.content.Intent')
                act = PythonActivity.mActivity
                intent = Intent()
                intent.setClassName(act, "org.timeruser.ServiceTimeruser")
                act.startService(intent)
                print("TimerUser: servico iniciado")
            except Exception as e:
                print(f"TimerUser: erro ao iniciar servico: {e}")
    def on_pause(self):
        try:
            if self.root.current == "sleep":
                Clock.schedule_once(lambda dt: voltar_para_frente(), 0.1)
                return True
        except: pass
        return True
    def on_resume(self):
        if self.root: self.root.verificar_horario()

if __name__ == "__main__":
    TimerUserApp().run()
