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
        app = App.get_running_app()
        if app and app.user_data_dir:
            return os.path.join(app.user_data_dir, "timeruser_config.json")
    except: pass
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
    try: os.makedirs(os.path.dirname(ARQ), exist_ok=True)
    except: pass
    with open(ARQ, "w") as f: json.dump(d, f)

def carregar_config():
    if os.path.exists(ARQ):
        try:
            with open(ARQ, "r") as f: return json.load(f)
        except: pass
    return {"inicio": "06:30","fim": "23:30","internet": True,"bloqueio_tela": True,"proteger_desinstalar": True, "setup_concluido": False}

def is_fora_horario(inicio, fim, agora):
    if inicio <= fim: return not (inicio <= agora <= fim)
    else: return not (agora >= inicio or agora <= fim)

def is_overlay_ativo():
    if not ANDROID: return True
    try: return Settings.canDrawOverlays(PythonActivity.mActivity)
    except: return False

def is_bateria_ok():
    if not ANDROID: return True
    try:
        pm = PythonActivity.mActivity.getSystemService(Context.POWER_SERVICE)
        return pm.isIgnoringBatteryOptimizations(PythonActivity.mActivity.getPackageName())
    except: return False

def abrir_overlay():
    if not ANDROID: return
    activity = PythonActivity.mActivity
    intent = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:" + activity.getPackageName()))
    activity.startActivity(intent)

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

def get_comp_admin():
    if not ANDROID: return None
    try:
        activity = PythonActivity.mActivity
        ComponentName = autoclass('android.content.ComponentName')
        pkg = activity.getPackageName()
        return ComponentName(pkg, pkg + ".TimerAdminReceiver")
    except: return None

def pedir_admin():
    if not ANDROID: return False
    try:
        activity = PythonActivity.mActivity
        comp = get_comp_admin()
        if not comp: return False
        dpm = activity.getSystemService(Context.DEVICE_POLICY_SERVICE)
        if not dpm.isAdminActive(comp):
            intent = Intent("android.app.action.ADD_DEVICE_ADMIN")
            intent.putExtra("android.app.extra.DEVICE_ADMIN", comp)
            intent.putExtra("android.app.extra.ADD_EXPLANATION", "Protecao contra desinstalacao. Para desativar, abra o app e digite a senha dos pais.")
            activity.startActivity(intent)
            return False
        return True
    except: return False

def is_admin_ativo():
    if not ANDROID: return False
    try:
        comp = get_comp_admin()
        if not comp: return False
        dpm = PythonActivity.mActivity.getSystemService(Context.DEVICE_POLICY_SERVICE)
        return dpm.isAdminActive(comp)
    except: return False

def remover_admin():
    if not ANDROID: return True
    try:
        comp = get_comp_admin()
        dpm = PythonActivity.mActivity.getSystemService(Context.DEVICE_POLICY_SERVICE)
        if comp and dpm.isAdminActive(comp):
            dpm.removeActiveAdmin(comp)
        return True
    except: return False

def voltar_para_frente():
    if not ANDROID: return
    try:
        activity = PythonActivity.mActivity
        activity.moveTaskToFront(activity.getTaskId(), 0)
    except: pass

def esconder_botoes():
    if not ANDROID: return
    try:
        View = autoclass("android.view.View")
        activity = PythonActivity.mActivity
        decor = activity.getWindow().getDecorView()
        flags = View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN
        decor.setSystemUiVisibility(flags)
    except: pass

class TelaSetup(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = BoxLayout(orientation='vertical', padding=20, spacing=12)
        lay.add_widget(Label(text="Corange Software", font_size='11sp', color=(0.6,0.6,0.6,1), size_hint_y=0.05))
        lay.add_widget(Label(text="Ativar Proteção Completa", font_size='22sp', bold=True, size_hint_y=0.12))
        lay.add_widget(Label(text="2 passos obrigatórios", font_size='12sp', color=(1,0.5,0,1), size_hint_y=0.08))
        self.lbl1 = Label(text="PASSO 1 - Travar tela\nStatus: NAO PERMITIDO", size_hint_y=0.18)
        btn1 = Button(text="PASSO 1 - Permitir sobre outros apps", background_color=(0.2,0.5,0.8,1), size_hint_y=0.14)
        btn1.bind(on_release=lambda x: abrir_overlay())
        lay.add_widget(self.lbl1); lay.add_widget(btn1)
        self.btn_admin = Button(text="PASSO 1B - Ativar Anti-desinstalar (Opcional)", background_color=(0.8,0.5,0.1,1), size_hint_y=0.10)
        self.btn_admin.bind(on_release=lambda x: pedir_admin())
        lay.add_widget(self.btn_admin)
        self.lbl2 = Label(text="PASSO 2 - Bateria\nStatus: NAO OTIMIZADO", size_hint_y=0.18)
        btn2 = Button(text="ATIVAR AGORA - PASSO 2", background_color=(0.2,0.5,0.8,1), size_hint_y=0.14)
        btn2.bind(on_release=lambda x: abrir_bateria())
        lay.add_widget(self.lbl2); lay.add_widget(btn2)
        self.btn_concluir = Button(text="CONCLUIR E SALVAR", background_color=(0.15,0.6,0.15,1), size_hint_y=0.14, bold=True, disabled=True)
        self.btn_concluir.bind(on_release=self.concluir)
        lay.add_widget(self.btn_concluir)
        self.add_widget(lay)
        Clock.schedule_interval(lambda dt: self.verificar(), 1)

    def verificar(self):
        if self.manager and self.manager.current != "setup": return
        ok_overlay = is_overlay_ativo()
        ok_admin = is_admin_ativo()
        ok2 = is_bateria_ok()
        ok_obrigatorio = ok_overlay and ok2
        self.lbl1.text = f"PASSO 1 - Travar tela\nOverlay:{'OK' if ok_overlay else 'FALTA'} Admin:{'OK' if ok_admin else 'OPCIONAL'}\nStatus: {'PERMITIDO' if ok_overlay else 'NAO PERMITIDO'}"
        self.lbl1.color = (0.2,0.9,0.2,1) if ok_overlay else (1,0.3,0.3,1)
        self.lbl2.text = f"PASSO 2 - Bateria\nStatus: {'OTIMIZADO' if ok2 else 'NAO OTIMIZADO'}"
        self.lbl2.color = (0.2,0.9,0.2,1) if ok2 else (1,0.3,0.3,1)
        self.btn_concluir.disabled = not ok_obrigatorio
        if ok_obrigatorio: self.btn_concluir.text = "TUDO PRONTO - CONCLUIR"

    def concluir(self, *a):
        cfg = carregar_config()
        cfg["setup_concluido"] = True
        salvar_config(cfg)
        self.manager.current = "config"

class TelaConfig(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.config = carregar_config()
        self.checks = {}
        self.ja_autenticado = False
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
        self.add_permissao(lay, "Proteger desinstalacao - pedir senha", "proteger_desinstalar")
        btn_salvar = Button(text="SALVAR CONFIGURACAO", background_color=(0.15,0.6,0.15,1), size_hint_y=0.13, bold=True)
        btn_salvar.bind(on_release=self.salvar); lay.add_widget(btn_salvar)
        btn_setup = Button(text="Rever Configuração de 2 Passos", size_hint_y=0.08)
        btn_setup.bind(on_release=lambda x: setattr(self.manager, 'current', 'setup'))
        lay.add_widget(btn_setup)
        btn_liberar = Button(text="LIBERAR DESINSTALAÇÃO", background_color=(0.8,0.1,0.1,1), size_hint_y=0.13, bold=True)
        btn_liberar.bind(on_release=self.liberar_desinstalacao)
        lay.add_widget(btn_liberar)
        self.add_widget(lay); self.atualizar_status_admin()

    def on_enter(self):
        if not carregar_config().get("setup_concluido", False):
            self.manager.current = "setup"; return
        if not self.ja_autenticado:
            box = BoxLayout(orientation='vertical', padding=20, spacing=10)
            box.add_widget(Label(text="Digite a senha dos pais para\nabrir as configurações:"))
            campo = TextInput(password=True, multiline=False); lbl = Label(text="", color=(1,0,0,1))
            box.add_widget(campo); box.add_widget(lbl)
            btn = Button(text="Entrar"); box.add_widget(btn)
            popup = Popup(title="Senha dos pais", content=box, size_hint=(0.85, 0.5), auto_dismiss=False)
            def confirmar(*a):
                if campo.text.strip().lower() == SENHA_MESTRE:
                    popup.dismiss()
                    self.ja_autenticado = True
                    self.config = carregar_config()
                    self.txt_inicio.text = self.config["inicio"]; self.txt_fim.text = self.config["fim"]
                    for chave, chk in self.checks.items(): chk.active = self.config.get(chave, False)
                    self.atualizar_status_admin()
                else:
                    lbl.text = "Senha incorreta!"; campo.text = ""
            btn.bind(on_release=confirmar); popup.open()
            return
        self.config = carregar_config()
        self.txt_inicio.text = self.config["inicio"]; self.txt_fim.text = self.config["fim"]
        for chave, chk in self.checks.items(): chk.active = self.config.get(chave, False)
        self.atualizar_status_admin()

    def atualizar_status_admin(self):
        if is_admin_ativo(): self.lbl_admin.text = "Protecao anti-desinstalar: ATIVA"; self.lbl_admin.color = (0.2,0.9,0.2,1)
        else: self.lbl_admin.text = "Protecao: OPCIONAL - Ative se quiser"; self.lbl_admin.color = (0.8,0.8,0.8,1)

    def pedir_senha_para_desativar(self, chk_ref=None):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text="Digite a senha dos pais para desativar:"))
        campo = TextInput(password=True, multiline=False); lbl = Label(text="", color=(1,0,0,1))
        box.add_widget(campo); box.add_widget(lbl)
        btn = Button(text="Confirmar senha"); box.add_widget(btn)
        popup = Popup(title="Senha dos pais", content=box, size_hint=(0.85, 0.5))
        def confirmar(*a):
            if campo.text.strip().lower() == SENHA_MESTRE:
                popup.dismiss(); remover_admin(); self.atualizar_status_admin()
                if chk_ref: chk_ref.active = False
            else:
                lbl.text = "Senha incorreta!"
                if chk_ref: Clock.schedule_once(lambda dt: setattr(chk_ref, 'active', True), 0.1)
        btn.bind(on_release=confirmar); popup.open()

    def liberar_desinstalacao(self, *a):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text="Digite a senha dos pais para\nliberar a desinstalação:"))
        campo = TextInput(password=True, multiline=False); lbl = Label(text="", color=(1,0,0,1))
        box.add_widget(campo); box.add_widget(lbl)
        btn = Button(text="Liberar agora"); box.add_widget(btn)
        popup = Popup(title="Liberar desinstalação", content=box, size_hint=(0.85, 0.5))
        def confirmar(*a):
            if campo.text.strip().lower() == SENHA_MESTRE:
                popup.dismiss(); remover_admin()
                self.config["proteger_desinstalar"] = False
                self.config["bloqueio_tela"] = False
                salvar_config(self.config)
                if "proteger_desinstalar" in self.checks: self.checks["proteger_desinstalar"].active = False
                if "bloqueio_tela" in self.checks: self.checks["bloqueio_tela"].active = False
                self.atualizar_status_admin()
                Popup(title="Liberado!", content=Label(text="Agora pode desinstalar segurando o ícone."), size_hint=(0.85, 0.4)).open()
            else: lbl.text = "Senha incorreta!"
        btn.bind(on_release=confirmar); popup.open()

    def add_permissao(self, lay, titulo, chave):
        box = BoxLayout(size_hint_y=0.11)
        chk = CheckBox(active=self.config.get(chave, False), size_hint_x=0.12)
        def ao_mudar(inst, val):
            self.config[chave] = val
            if chave == "proteger_desinstalar" and not val: self.pedir_senha_para_desativar(chk)
            if chave == "proteger_desinstalar" and val: pedir_admin()
        chk.bind(active=ao_mudar)
        self.checks[chave] = chk
        lbl = Label(text=titulo, halign='left', valign='middle', font_size='12sp', text_size=(Window.width*0.75, None), size_hint_x=0.88)
        box.add_widget(chk); box.add_widget(lbl); lay.add_widget(box)

    def salvar(self, *a):
        self.config["inicio"] = self.txt_inicio.text.strip(); self.config["fim"] = self.txt_fim.text.strip()
        salvar_config(self.config)
        self.ja_autenticado = True
        self.manager.verificar_horario(forcar=False)

class TelaSleep(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.evento_travamento = None
        self.evento_contagem = None
        self.tempo_restante = 300
        self.lay = BoxLayout(orientation='vertical', padding=30, spacing=15)
        self.lbl_titulo = Label(text="Hora de dormir!", font_size='26sp', bold=True, size_hint_y=0.25)
        self.lbl_msg = Label(text="Vai dormir.\nO celular vai desligar em 5:00", font_size='18sp', size_hint_y=0.25)
        self.lbl_bloqueado = Label(text="DISPOSITIVO BLOQUEADO", font_size='16sp', color=(1,0.2,0.2,1), bold=True, size_hint_y=0.08)
        self.campo_senha = TextInput(hint_text="Senha do responsável", password=True, multiline=False, size_hint_y=0.11, font_size='18sp')
        self.campo_senha.bind(on_text_validate=self.checar_senha)
        self.lbl_erro = Label(text="", color=(1,0.3,0.3,1), size_hint_y=0.06)
        self.btn = Button(text="Desbloquear", size_hint_y=0.13, background_color=(0.2,0.5,0.8,1), bold=True)
        self.btn.bind(on_release=self.checar_senha)
        self.lay.add_widget(self.lbl_titulo); self.lay.add_widget(self.lbl_msg)
        self.lay.add_widget(self.lbl_bloqueado); self.lay.add_widget(self.campo_senha)
        self.lay.add_widget(self.lbl_erro); self.lay.add_widget(self.btn)
        self.add_widget(self.lay)

    def on_enter(self):
        cfg = carregar_config()
        if cfg.get("internet"): set_internet(False)
        self.tempo_restante = 300
        Window.clearcolor = (0.15,0.15,0.15,1)
        self.lay.opacity = 1
        self.campo_senha.disabled = False
        self.btn.disabled = False
        self.lbl_msg.text = "Vai dormir.\nO celular vai desligar em 5:00\nDigite a senha para continuar"
        esconder_botoes()
        if self.evento_travamento: self.evento_travamento.cancel()
        # Volta pra frente a cada 0.5s e esconde botoes de novo - criança não consegue fechar no quadrado
        self.evento_travamento = Clock.schedule_interval(lambda dt: (voltar_para_frente(), esconder_botoes()), 0.5)
        if self.evento_contagem: self.evento_contagem.cancel()
        self.evento_contagem = Clock.schedule_interval(self.contagem, 1)
        self.campo_senha.text = ""; self.lbl_erro.text = ""
        Clock.schedule_once(lambda dt: setattr(self.campo_senha, 'focus', True), 0.3)

    def contagem(self, dt):
        self.tempo_restante -= 1
        m = self.tempo_restante // 60
        s = self.tempo_restante % 60
        self.lbl_msg.text = f"Vai dormir.\nDesligando em {m}:{s:02d}\nDigite a senha para continuar"
        if self.tempo_restante <= 0:
            if self.evento_contagem: self.evento_contagem.cancel()
            self.fingir_desligamento()
            return False
        return True

    def fingir_desligamento(self):
        # Fica 5 segundos tudo preto, parece que desligou. SEM mexer no brilho, SEM pedir senha do Android
        Window.clearcolor = (0,0,0,1)
        self.lay.opacity = 0
        # Depois volta sozinha com mais 5 minutos - loop infinito. Se religar, cai aqui de novo
        Clock.schedule_once(lambda dt: self.on_enter(), 5)

    def on_leave(self):
        if self.evento_travamento: self.evento_travamento.cancel()
        if self.evento_contagem: self.evento_contagem.cancel()

    def checar_senha(self, *a):
        if self.campo_senha.text.strip().lower() == SENHA_MESTRE:
            self.campo_senha.text = ""; self.lbl_erro.text = ""
            if self.evento_travamento: self.evento_travamento.cancel()
            if self.evento_contagem: self.evento_contagem.cancel()
            set_internet(True)
            try:
                cfg = carregar_config()
                h, m = map(int, cfg["inicio"].split(":"))
                agora = datetime.now()
                liberar_ate = agora.replace(hour=h, minute=m, second=0, microsecond=0)
                if liberar_ate <= agora:
                    liberar_ate += timedelta(days=1)
                self.manager.liberado_por_senha_ate = liberar_ate
            except:
                self.manager.liberado_por_senha_ate = datetime.now() + timedelta(hours=8)
            self.manager.current = "config"
        else:
            self.lbl_erro.text = "Senha incorreta!"; self.campo_senha.text = ""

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
            if self.current == "sleep": voltar_para_frente(); return True
            if self.current == "setup": return True
        return False

    def verificar_horario(self, forcar=False):
        cfg = carregar_config()
        if not cfg.get("setup_concluido", False): return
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
