# ADM Lar - Corange - Versão Celular - #465 COMPLETA - LETRAS 2X + BOTÃO PAGAR NA COMPRAS + SEM CESTINHO + SOBRE
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
import sqlite3
import os
import wave, math, struct, time
from datetime import datetime, timedelta
from kivy.utils import platform

if platform == 'android':
    try:
        from android.storage import app_storage_path
        DB = os.path.join(app_storage_path(), "banco.db")
    except:
        DB = os.path.join(os.path.expanduser("~"), "banco.db")
else:
    DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "banco.db")

conn = sqlite3.connect(DB, check_same_thread=False)
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS contas (id INTEGER PRIMARY KEY, nome TEXT, vencimento TEXT, valor REAL, pago INTEGER, mes_ano TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS compras (id INTEGER PRIMARY KEY, item TEXT, valor REAL, comprado INTEGER DEFAULT 0, mes_ano TEXT)")
try:
    cur.execute("ALTER TABLE compras ADD COLUMN pago INTEGER DEFAULT 0")
    conn.commit()
except:
    pass
cur.execute("CREATE TABLE IF NOT EXISTS salarios (mes_ano TEXT PRIMARY KEY, salario REAL)")
conn.commit()

MESES = ["Janeiro","Fevereiro","Março","Abril","Maio","Junho","Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"]
mes_atual = [12]
ano_atual = [2026]

F_TITULO = 32
F_TOTAL = 28
F_MEDIA = 22
F_PEQUENA = 20

def fmt_br(valor):
    try:
        s = f"{float(valor):,.2f}"
    except:
        s = "0,00"
    return s.replace(",", "V").replace(".", ",").replace("V", ".")

def mes_ano_str(m, a):
    return f"{m:02d}/{a}"

def get_salario(m, a):
    r = cur.execute("SELECT salario FROM salarios WHERE mes_ano=?", (mes_ano_str(m,a),)).fetchone()
    return float(r[0]) if r and float(r[0]) != 0 else 0.0

def get_pago(m, a):
    ma = mes_ano_str(m,a)
    return sum([x[0] for x in cur.execute("SELECT valor FROM contas WHERE pago=1 AND nome!='Compras' AND mes_ano=?", (ma,)).fetchall()])

# CORRIGIDO: agora só soma o que está PAGO. Se tirar o PAGO, desconta.
def get_compras(m, a):
    ma = mes_ano_str(m,a)
    return sum([x[0] for x in cur.execute("SELECT valor FROM compras WHERE pago=1 AND mes_ano=?", (ma,)).fetchall()])

def get_compras_total_lista(m, a):
    # Valor das Compras = só itens PAGOS
    return get_compras(m, a)

def get_dinheiro_disponivel(m, a):
    sal = get_salario(m, a)
    sobra = get_sobra(m, a)
    pago = get_pago(m, a)
    return sal + sobra - pago

def get_sobra(m, a):
    if m == 1:
        pm, pa = 12, a-1
    else:
        pm, pa = m-1, a
    if pa < 2026 or (pa == 2026 and pm < 12):
        return 0
    sal = get_salario(pm, pa)
    if sal == 0:
        return 0
    sobra = sal - get_pago(pm, pa) - get_compras(pm, pa)
    return sobra if sobra > 0 else 0

def sync_compras_conta(m, a):
    ma = mes_ano_str(m, a)
    total_comprado = get_compras(m, a)
    existe = cur.execute("SELECT id, pago FROM contas WHERE nome='Compras' AND mes_ano=?", (ma,)).fetchone()
    venc = f"20/{m:02d}/{a}"
    pago_compras = 1 if total_comprado > 0 else 0
    if total_comprado > 0:
        if existe:
            cur.execute("UPDATE contas SET valor=?, vencimento=?, pago=? WHERE id=?", (total_comprado, venc, pago_compras, existe[0]))
        else:
            cur.execute("INSERT INTO contas (nome, vencimento, valor, pago, mes_ano) VALUES (?,?,?,?,?)", ("Compras", venc, total_comprado, pago_compras, ma))
        conn.commit()
    else:
        if existe:
            cur.execute("DELETE FROM contas WHERE id=?", (existe[0],))
            conn.commit()

def zerar_todos_dados():
    cur.execute("DELETE FROM contas")
    cur.execute("DELETE FROM compras")
    cur.execute("DELETE FROM salarios")
    conn.commit()

# ================= BIP SONORO =================
def criar_bip():
    caminho = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bip.wav")
    if os.path.exists(caminho):
        return caminho
    try:
        taxa = 44100
        dur = 0.4
        with wave.open(caminho, 'w') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(taxa)
            for i in range(int(taxa * dur)):
                v = int(32767 * 0.8 * math.sin(2 * math.pi * 880 * i / taxa))
                w.writeframes(struct.pack('<h', v))
        return caminho
    except:
        return None

def tocar_bip(vezes=3):
    try:
        from kivy.core.audio import SoundLoader
        caminho = criar_bip()
        if caminho:
            som = SoundLoader.load(caminho)
            if som:
                for _ in range(vezes):
                    som.play()
                    time.sleep(0.5)
    except Exception as e:
        print(f"Bip: {e}")
    try:
        from plyer import vibrator
        vibrator.vibrate(0.5)
    except:
        pass
    try:
        if platform == 'android':
            from jnius import autoclass
            RingtoneManager = autoclass('android.media.RingtoneManager')
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            activity = PythonActivity.mActivity
            uri = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION)
            ring = RingtoneManager.getRingtone(activity, uri)
            if ring:
                ring.play()
    except Exception as e:
        print(f"Toque notificacao: {e}")

# ================= CAMPOS SIMPLES =================
class DinheiroInput(TextInput):
    def __init__(self, **kwargs):
        kwargs['multiline'] = False
        kwargs['font_size'] = F_MEDIA
        super().__init__(**kwargs)
        self.bind(focus=self.ao_sair)
    def ao_sair(self, instance, focado):
        if focado or not self.text.strip():
            return
        v = self.get_valor_float()
        if v > 0:
            self.text = fmt_br(v)
    def get_valor_float(self):
        t = self.text.strip().replace('R$', '').replace(' ', '').replace('.', '').replace(',', '.')
        try:
            return float(t) if t else 0.0
        except:
            return 0.0

class DataInput(TextInput):
    def __init__(self, **kwargs):
        kwargs['multiline'] = False
        kwargs['font_size'] = F_MEDIA
        super().__init__(**kwargs)
        self.bind(focus=self.ao_sair)
    def ao_sair(self, instance, focado):
        if focado or not self.text.strip():
            return
        numeros = ''.join([c for c in self.text if c.isdigit()])
        if len(numeros) == 8:
            self.text = f"{numeros[:2]}/{numeros[2:4]}/{numeros[4:]}"
        elif len(numeros) == 6:
            self.text = f"{numeros[:2]}/{numeros[2:4]}/20{numeros[4:]}"

# ================= ALARME =================
def _codigo_alarme(nome, vencimento):
    return abs(hash(nome + vencimento)) % 100000

def agendar_alarme(nome, vencimento, valor):
    if platform != 'android':
        return
    try:
        from jnius import autoclass, cast
        dia, mes, ano = map(int, vencimento.split("/"))
        data_alarme = datetime(ano, mes, dia, 8, 0) - timedelta(days=1)
        if data_alarme < datetime.now():
            return
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        activity = PythonActivity.mActivity
        AlarmManager = autoclass('android.app.AlarmManager')
        PendingIntent = autoclass('android.app.PendingIntent')
        Intent = autoclass('android.content.Intent')
        Context = autoclass('android.content.Context')
        intent = Intent(activity, PythonActivity)
        intent.setAction(f"ALARME_{nome}_{vencimento}")
        intent.putExtra("alarme_nome", nome)
        intent.putExtra("alarme_venc", vencimento)
        intent.putExtra("alarme_valor", float(valor))
        codigo = _codigo_alarme(nome, vencimento)
        pending = PendingIntent.getActivity(activity, codigo, intent, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE)
        alarm = cast(AlarmManager, activity.getSystemService(Context.ALARM_SERVICE))
        alarm.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, int(data_alarme.timestamp() * 1000), pending)
    except Exception as e:
        print(f"Não deu pra agendar alarme: {e}")

def cancelar_alarme(nome, vencimento):
    if platform != 'android':
        return
    try:
        from jnius import autoclass
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        activity = PythonActivity.mActivity
        PendingIntent = autoclass('android.app.PendingIntent')
        Intent = autoclass('android.content.Intent')
        intent = Intent(activity, PythonActivity)
        intent.setAction(f"ALARME_{nome}_{vencimento}")
        codigo = _codigo_alarme(nome, vencimento)
        pending = PendingIntent.getActivity(activity, codigo, intent, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE)
        pending.cancel()
    except Exception as e:
        print(f"Não deu pra cancelar alarme: {e}")

def pedir_permissao_notificacao():
    if platform != 'android':
        return
    try:
        from android.permissions import request_permissions, Permission
        request_permissions([Permission.POST_NOTIFICATIONS])
    except Exception as e:
        print(f"Permissão notificação: {e}")

def mostrar_notificacao(titulo, mensagem):
    try:
        from plyer import notification
        notification.notify(title=titulo, message=mensagem, app_name="ADM Lar", timeout=10)
    except Exception as e:
        print(f"Notificação: {e}")

def verificar_alarmes_ao_abrir():
    hoje = datetime.now().date()
    amanha = hoje + timedelta(days=1)
    rows = cur.execute("SELECT nome, vencimento, valor FROM contas WHERE pago=0 AND nome!='Compras'").fetchall()
    tem_vencida = False
    tem_hoje = False
    for nome, venc, val in rows:
        try:
            dia, mes, ano = map(int, venc.split("/"))
            data_venc = datetime(ano, mes, dia).date()
        except:
            continue
        if data_venc < hoje:
            tem_vencida = True
            mostrar_notificacao("ADM Lar - Conta atrasada", f"{nome} venceu dia {venc} - R$ {fmt_br(val)}")
        elif data_venc == hoje:
            tem_hoje = True
            mostrar_notificacao("ADM Lar - Vence hoje!", f"{nome} vence HOJE ({venc}) - R$ {fmt_br(val)}")
        elif data_venc == amanha:
            mostrar_notificacao("ADM Lar - Vence amanhã", f"{nome} vence amanhã ({venc}) - R$ {fmt_br(val)}")
    if tem_vencida or tem_hoje:
        tocar_bip(3)

class AbaContas(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self._trocando_mes = False
        self._ja_apitou = False
        self.aba_compras = None
        self.scroll = ScrollView(do_scroll_x=False, bar_width=12, scroll_type=['bars','content'])
        self.conteudo = BoxLayout(orientation="vertical", padding=10, spacing=8, size_hint_y=None)
        self.conteudo.bind(minimum_height=self.conteudo.setter("height"))
        self.scroll.add_widget(self.conteudo)
        self.add_widget(self.scroll)
        self.lbl_titulo = Label(text="Dezembro / 2026", font_size=F_TITULO, bold=True, color=(0.3,0.7,0.3,1), size_hint_y=None, height=50)
        self.conteudo.add_widget(self.lbl_titulo)
        self.lbl_alarme = Label(text="", font_size=F_PEQUENA, bold=True, size_hint_y=None, height=50)
        self.conteudo.add_widget(self.lbl_alarme)
        self.lbl_total = Label(text="TOTAL QUE VOCÊ TEM:\nR$ 0,00", font_size=F_TOTAL, bold=True, size_hint_y=None, height=75, halign="center", valign="middle")
        self.lbl_total.bind(size=self.lbl_total.setter("text_size"))
        self.conteudo.add_widget(self.lbl_total)
        self.lbl_sobra = Label(text="Sobra do mês anterior: R$ 0,00", font_size=F_PEQUENA, size_hint_y=None, height=35)
        self.conteudo.add_widget(self.lbl_sobra)
        self.lbl_resumo = Label(text="", font_size=F_PEQUENA, size_hint_y=None, height=110)
        self.conteudo.add_widget(self.lbl_resumo)
        box_sal = BoxLayout(size_hint_y=None, height=55, spacing=5)
        box_sal.add_widget(Label(text="Salário R$:", font_size=F_MEDIA, size_hint_x=0.4))
        self.entry_salario = DinheiroInput(hint_text="Ex: 1900 ou 1900,50")
        self.entry_salario.bind(text=self.ao_digitar_salario)
        box_sal.add_widget(self.entry_salario)
        self.conteudo.add_widget(box_sal)
        self.conteudo.add_widget(Label(text="Adicionar Conta:", font_size=F_TOTAL, bold=True, size_hint_y=None, height=40))
        self.entry_nome = TextInput(hint_text="Ex: Luz, Água, Pensão", multiline=False, font_size=F_MEDIA, size_hint_y=None, height=55)
        self.conteudo.add_widget(self.entry_nome)
        self.entry_valor = DinheiroInput(hint_text="Valor R$ - Ex: 70,50")
        self.entry_valor.size_hint_y = None
        self.entry_valor.height = 55
        self.conteudo.add_widget(self.entry_valor)
        self.entry_venc = DataInput(hint_text="Vencimento - Ex: 20/12/2026")
        self.entry_venc.size_hint_y = None
        self.entry_venc.height = 55
        self.conteudo.add_widget(self.entry_venc)
        btn_add = Button(text="Adicionar Conta +", font_size=F_MEDIA, background_color=(0.2,0.7,0.2,1), size_hint_y=None, height=60)
        btn_add.bind(on_press=self.adicionar_conta)
        self.conteudo.add_widget(btn_add)
        self.lista = BoxLayout(orientation="vertical", spacing=6, size_hint_y=None)
        self.lista.bind(minimum_height=self.lista.setter("height"))
        self.conteudo.add_widget(self.lista)
        self.carregar_salario()
        self.atualizar()

    def carregar_salario(self):
        self._trocando_mes = True
        sal = get_salario(mes_atual[0], ano_atual[0])
        self.entry_salario.text = fmt_br(sal) if sal > 0 else ""
        self._trocando_mes = False

    def ao_digitar_salario(self, instance, valor):
        if self._trocando_mes:
            return
        self.salvar_salario()
        self.atualizar()

    def salvar_salario(self):
        val = self.entry_salario.get_valor_float()
        if val > 0:
            cur.execute("INSERT OR REPLACE INTO salarios (mes_ano, salario) VALUES (?,?)", (mes_ano_str(mes_atual[0], ano_atual[0]), val))
            conn.commit()

    def atualizar(self):
        m, a = mes_atual[0], ano_atual[0]
        sync_compras_conta(m, a)
        self.lbl_titulo.text = f"{MESES[m-1]} / {a}"
        salario = self.entry_salario.get_valor_float() if hasattr(self.entry_salario, 'get_valor_float') else 0
        sobra = get_sobra(m, a)
        total = salario + sobra
        ma = mes_ano_str(m, a)
        pago = sum([x[0] for x in cur.execute("SELECT valor FROM contas WHERE pago=1 AND nome!='Compras' AND mes_ano=?", (ma,)).fetchall()])
        a_pagar = sum([x[0] for x in cur.execute("SELECT valor FROM contas WHERE pago=0 AND nome!='Compras' AND mes_ano=?", (ma,)).fetchall()])
        compras = get_compras(m, a)
        sobrou = total - pago - compras
        total = sobrou
        self.lbl_total.text = f"TOTAL QUE VOCÊ TEM:\nR$ {fmt_br(total)}"
        self.lbl_sobra.text = f"Sobra do mês anterior: R$ {fmt_br(sobra)}"
        self.lbl_resumo.text = f"A PAGAR: R$ {fmt_br(a_pagar)}\nPAGO: R$ {fmt_br(pago)}\nCompras: R$ {fmt_br(compras)}\nSOBROU: R$ {fmt_br(sobrou)}"
        hoje = datetime.now().date()
        amanha = hoje + timedelta(days=1)
        alarmes = []
        for nome_c, venc_c, val_c in cur.execute("SELECT nome, vencimento, valor FROM contas WHERE pago=0 AND nome!='Compras'").fetchall():
            try:
                dia, mes, ano = map(int, venc_c.split("/"))
                data_venc = datetime(ano, mes, dia).date()
            except:
                continue
            if data_venc < hoje:
                alarmes.append(f"ATRASADA: {nome_c} venceu {venc_c}")
            elif data_venc == hoje:
                alarmes.append(f"VENCE HOJE: {nome_c} - R$ {fmt_br(val_c)}")
            elif data_venc == amanha:
                alarmes.append(f"VENCE AMANHÃ: {nome_c} - R$ {fmt_br(val_c)}")
        if alarmes:
            self.lbl_alarme.text = "\n".join(alarmes[:2])
            self.lbl_alarme.color = (1, 0.2, 0.2, 1)
            self.lbl_alarme.height = 50 * len(alarmes[:2])
            if not self._ja_apitou and any("ATRASADA" in x or "VENCE HOJE" in x for x in alarmes):
                self._ja_apitou = True
                tocar_bip(2)
        else:
            self.lbl_alarme.text = ""
            self.lbl_alarme.height = 0
            self._ja_apitou = False
        self.lista.clear_widgets()
        rows = cur.execute("SELECT id, nome, vencimento, valor, pago FROM contas WHERE mes_ano=?", (ma,)).fetchall()
        for id_c, nome, venc, val, pago_flag in rows:
            box = BoxLayout(size_hint_y=None, height=75, spacing=5)
            box.add_widget(Label(text=f"{nome}\nVence {venc} - R$ {fmt_br(val)}", font_size=F_MEDIA, halign="left", valign="middle"))
            btn_pago = Button(text="PAGO" if pago_flag else "A PAGAR", font_size=F_MEDIA, size_hint_x=0.35)
            btn_pago.bind(on_press=lambda btn, cid=id_c, p=pago_flag, n=nome, v=venc: self.alternar_pago(cid, p, n, v))
            box.add_widget(btn_pago)
            btn_del = Button(text="X", font_size=F_MEDIA, size_hint_x=0.15)
            btn_del.bind(on_press=lambda btn, cid=id_c, n=nome, v=venc: self.excluir(cid, n, v))
            box.add_widget(btn_del)
            self.lista.add_widget(box)
        if hasattr(self, 'aba_compras') and self.aba_compras is not None:
            try:
                self.aba_compras.atualizar_somente_topo()
            except:
                pass

    def adicionar_conta(self, btn):
        nome = self.entry_nome.text.strip()
        if not nome:
            return
        val = self.entry_valor.get_valor_float()
        if val <= 0:
            return
        venc = self.entry_venc.text.strip() or "20/12/2026"
        nums = ''.join([c for c in venc if c.isdigit()])
        if len(nums) == 8 and '/' not in venc:
            venc = f"{nums[:2]}/{nums[2:4]}/{nums[4:]}"
        ma = mes_ano_str(mes_atual[0], ano_atual[0])
        cur.execute("INSERT INTO contas (nome, vencimento, valor, pago, mes_ano) VALUES (?,?,?,?,?)", (nome, venc, val, 0, ma))
        conn.commit()
        agendar_alarme(nome, venc, val)
        self.entry_nome.text = ""
        self.entry_valor.text = ""
        self.entry_venc.text = ""
        self._ja_apitou = False
        self.atualizar()

    def alternar_pago(self, cid, pago_atual, nome="", venc=""):
        novo = 0 if pago_atual else 1
        cur.execute("UPDATE contas SET pago=? WHERE id=?", (novo, cid))
        conn.commit()
        if nome == "Compras":
            ma = mes_ano_str(mes_atual[0], ano_atual[0])
            cur.execute("UPDATE compras SET pago=? WHERE mes_ano=?", (novo, ma))
            conn.commit()
        if novo == 1:
            cancelar_alarme(nome, venc)
        else:
            r = cur.execute("SELECT valor FROM contas WHERE id=?", (cid,)).fetchone()
            if r:
                agendar_alarme(nome, venc, r[0])
        self._ja_apitou = False
        self.atualizar()
        if hasattr(self, 'aba_compras') and self.aba_compras:
            self.aba_compras.atualizar()

    def excluir(self, cid, nome="", venc=""):
        cur.execute("DELETE FROM contas WHERE id=?", (cid,))
        conn.commit()
        cancelar_alarme(nome, venc)
        self.atualizar()

class AbaCompras(BoxLayout):
    def __init__(self, aba_contas, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.aba_compras = None
        self.aba_contas = aba_contas
        self.scroll = ScrollView(do_scroll_x=False, bar_width=12, scroll_type=['bars','content'])
        self.conteudo = BoxLayout(orientation="vertical", padding=10, spacing=8, size_hint_y=None)
        self.conteudo.bind(minimum_height=self.conteudo.setter("height"))
        self.scroll.add_widget(self.conteudo)
        self.add_widget(self.scroll)
        self.conteudo.add_widget(Label(text="Lista de Compras", font_size=F_TITULO, bold=True, size_hint_y=None, height=50))
        # TOPO COM IDENTIFICAÇÃO DO LADO ESQUERDO
        box_total = BoxLayout(size_hint_y=None, height=130, spacing=5, orientation="vertical")
        self.lbl_dinheiro = Label(text="Dinheiro Total: R$ 0,00", font_size=F_MEDIA, bold=True, size_hint_y=None, height=38, halign="left", valign="middle")
        self.lbl_total_compras = Label(text="Valor das Compras: R$ 0,00", font_size=F_MEDIA, bold=True, size_hint_y=None, height=38, halign="left", valign="middle")
        self.lbl_resta = Label(text="Sobra do mês: R$ 0,00", font_size=F_MEDIA, bold=True, color=(0.3,0.9,0.3,1), size_hint_y=None, height=38, halign="left", valign="middle")
        self.lbl_dinheiro.bind(size=self.lbl_dinheiro.setter("text_size"))
        self.lbl_total_compras.bind(size=self.lbl_total_compras.setter("text_size"))
        self.lbl_resta.bind(size=self.lbl_resta.setter("text_size"))
        box_total.add_widget(self.lbl_dinheiro)
        box_total.add_widget(self.lbl_total_compras)
        box_total.add_widget(self.lbl_resta)
        self.conteudo.add_widget(box_total)
        self.entry_item = TextInput(hint_text="Ex: Arroz, Feijão", multiline=False, font_size=F_MEDIA, size_hint_y=None, height=55)
        self.conteudo.add_widget(self.entry_item)
        self.entry_valor = DinheiroInput(hint_text="Valor R$ - Ex: 22,50")
        self.entry_valor.size_hint_y = None
        self.entry_valor.height = 55
        self.conteudo.add_widget(self.entry_valor)
        btn = Button(text="Adicionar Item +", font_size=F_MEDIA, background_color=(0.2,0.4,0.9,1), size_hint_y=None, height=60)
        btn.bind(on_press=self.adicionar)
        self.conteudo.add_widget(btn)
        self.lista = BoxLayout(orientation="vertical", spacing=6, size_hint_y=None)
        self.lista.bind(minimum_height=self.lista.setter("height"))
        self.conteudo.add_widget(self.lista)
        self.btn_pagar_tudo = Button(text="PAGAR COMPRAS", font_size=F_MEDIA, background_color=(0.2,0.7,0.2,1), size_hint_y=None, height=60)
        self.btn_pagar_tudo.bind(on_press=self.pagar_todas)
        self.conteudo.add_widget(self.btn_pagar_tudo)
        self.atualizar()

    def atualizar_somente_topo(self):
        m, a = mes_atual[0], ano_atual[0]
        dinheiro = get_dinheiro_disponivel(m, a)
        total_lista = get_compras_total_lista(m, a)
        resta = dinheiro - total_lista
        self.lbl_dinheiro.text = f"Dinheiro Total: R$ {fmt_br(dinheiro)}"
        self.lbl_total_compras.text = f"Valor das Compras: R$ {fmt_br(total_lista)}"
        self.lbl_resta.text = f"Sobra do mês: R$ {fmt_br(resta)}"
        self.lbl_resta.color = (0.3,0.9,0.3,1) if resta >= 0 else (1,0.2,0.2,1)
        total_itens = sum([x[0] for x in cur.execute("SELECT valor FROM compras WHERE mes_ano=?", (mes_ano_str(m,a),)).fetchall()])
        pago_compras = get_compras(m, a)
        if total_itens > 0 and pago_compras >= total_itens:
            self.btn_pagar_tudo.text = "COMPRAS PAGAS ✓ - Toque p/ desfazer"
        elif total_itens > 0:
            # Botão PAGAR mostra só o que falta pagar (A PAGAR)
            falta = total_itens - pago_compras
            self.btn_pagar_tudo.text = f"PAGAR COMPRAS - R$ {fmt_br(falta)}"
        else:
            self.btn_pagar_tudo.text = "PAGAR COMPRAS"

    def atualizar(self):
        self.atualizar_somente_topo()
        self.lista.clear_widgets()
        ma = mes_ano_str(mes_atual[0], ano_atual[0])
        rows = cur.execute("SELECT id, item, valor, comprado, pago FROM compras WHERE mes_ano=?", (ma,)).fetchall()
        for id_c, item, val, comprado, pago in rows:
            # SEM BOTÃO CESTINHO - só PAGO
            box_item = BoxLayout(orientation="vertical", size_hint_y=None, height=125, spacing=3)
            box1 = BoxLayout(size_hint_y=None, height=60, spacing=5)
            box1.add_widget(Label(text=f"{item} - R$ {fmt_br(val)}", font_size=F_MEDIA, halign="left", valign="middle"))
            btn_del = Button(text="X", font_size=F_MEDIA, size_hint_x=0.18)
            btn_del.bind(on_press=lambda b, cid=id_c: self.excluir(cid))
            box1.add_widget(btn_del)
            box_item.add_widget(box1)
            btn_pago = Button(text="PAGO" if pago else "A PAGAR", font_size=F_MEDIA, size_hint_y=None, height=55, background_color=(0.2,0.7,0.2,1) if pago else (0.5,0.5,0.5,1))
            btn_pago.bind(on_press=lambda b, cid=id_c, p=pago: self.alternar_pago(cid, p))
            box_item.add_widget(btn_pago)
            self.lista.add_widget(box_item)

    def pagar_todas(self, btn):
        ma = mes_ano_str(mes_atual[0], ano_atual[0])
        total_itens = sum([x[0] for x in cur.execute("SELECT valor FROM compras WHERE mes_ano=?", (ma,)).fetchall()])
        if total_itens <= 0:
            return
        pago_atual = get_compras(mes_atual[0], ano_atual[0])
        novo = 0 if pago_atual >= total_itens else 1
        cur.execute("UPDATE compras SET pago=? WHERE mes_ano=?", (novo, ma))
        conn.commit()
        self.atualizar()
        self.aba_contas.atualizar()

    def adicionar(self, btn):
        item = self.entry_item.text.strip()
        if not item:
            return
        val = self.entry_valor.get_valor_float()
        if val <= 0:
            return
        ma = mes_ano_str(mes_atual[0], ano_atual[0])
        cur.execute("INSERT INTO compras (item, valor, comprado, pago, mes_ano) VALUES (?,?,0,0,?)", (item, val, ma))
        conn.commit()
        self.entry_item.text = ""
        self.entry_valor.text = ""
        self.atualizar()
        self.aba_contas.atualizar()

    def alternar_pago(self, cid, pago_atual):
        novo = 0 if pago_atual else 1
        cur.execute("UPDATE compras SET pago=? WHERE id=?", (novo, cid))
        conn.commit()
        self.atualizar()
        self.aba_contas.atualizar()

    def excluir(self, cid):
        cur.execute("DELETE FROM compras WHERE id=?", (cid,))
        conn.commit()
        self.atualizar()
        self.aba_contas.atualizar()

class AbaConfiguracao(BoxLayout):
    def __init__(self, aba_contas, aba_compras, **kwargs):
        super().__init__(orientation="vertical", padding=10, spacing=10, **kwargs)
        self.aba_contas = aba_contas
        self.aba_compras = aba_compras
        self.add_widget(Label(text="Configuração", font_size=F_TITULO, bold=True, size_hint_y=None, height=50))
        self.add_widget(Label(text="ADM Lar - Corange\nVersão Celular", font_size=F_MEDIA, halign="center"))

class AbaSobre(BoxLayout):
    def __init__(self, aba_contas, aba_compras, **kwargs):
        super().__init__(orientation="vertical", padding=10, spacing=10, **kwargs)
        self.aba_contas = aba_contas
        self.aba_compras = aba_compras
        self.add_widget(Label(text="Sobre", font_size=F_TITULO, bold=True, size_hint_y=None, height=50))
        self.add_widget(Label(text="Desenvolvedor:\nGiovane Corange", font_size=F_MEDIA, bold=True, halign="center", size_hint_y=None, height=80))
        self.add_widget(Label(text="WhatsApp / Pix:\n51993359782", font_size=F_MEDIA, halign="center", size_hint_y=None, height=80))
        btn_zerar = Button(text="Zerar todos os Dados", font_size=F_MEDIA, background_color=(0.8,0.1,0.1,1), size_hint_y=None, height=65)
        btn_zerar.bind(on_press=self.zerar)
        self.add_widget(btn_zerar)
        self.add_widget(Label(text="Isso apaga todas as contas,\ncompras e salários.", font_size=F_PEQUENA, halign="center"))

    def zerar(self, btn):
        zerar_todos_dados()
        self.aba_contas.carregar_salario()
        self.aba_contas.atualizar()
        self.aba_compras.atualizar()

class TelaPrincipal(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        box_mes = BoxLayout(size_hint_y=None, height=60, spacing=5, padding=5)
        btn_ant = Button(text="< ANTERIOR", font_size=F_MEDIA)
        btn_ant.bind(on_press=lambda x: self.trocar_mes(-1))
        btn_prox = Button(text="PRÓXIMO >", font_size=F_MEDIA)
        btn_prox.bind(on_press=lambda x: self.trocar_mes(1))
        box_mes.add_widget(btn_ant)
        box_mes.add_widget(btn_prox)
        self.add_widget(box_mes)
        self.aba_contas = AbaContas()
        self.aba_compras = AbaCompras(self.aba_contas)
        self.aba_contas.aba_compras = self.aba_compras
        self.aba_config = AbaConfiguracao(self.aba_contas, self.aba_compras)
        self.aba_sobre = AbaSobre(self.aba_contas, self.aba_compras)
        tabs = TabbedPanel(do_default_tab=False)
        tab1 = TabbedPanelItem(text="Contas")
        tab1.add_widget(self.aba_contas)
        tab2 = TabbedPanelItem(text="Compras")
        tab2.add_widget(self.aba_compras)
        tab3 = TabbedPanelItem(text="Configuração")
        tab3.add_widget(self.aba_config)
        tab4 = TabbedPanelItem(text="Sobre")
        tab4.add_widget(self.aba_sobre)
        tabs.add_widget(tab1)
        tabs.add_widget(tab2)
        tabs.add_widget(tab3)
        tabs.add_widget(tab4)
        self.add_widget(tabs)

    def trocar_mes(self, delta):
        m = mes_atual[0] + delta
        a = ano_atual[0]
        if m < 1:
            m = 12
            a -= 1
        elif m > 12:
            m = 1
            a += 1
        mes_atual[0] = m
        ano_atual[0] = a
        self.aba_contas.carregar_salario()
        self.aba_contas.atualizar()
        self.aba_compras.atualizar()

class ADMApp(App):
    def build(self):
        self.title = "ADM Lar - Corange"
        return TelaPrincipal()
    def on_start(self):
        pedir_permissao_notificacao()
        verificar_alarmes_ao_abrir()

if __name__ == "__main__":
    ADMApp().run()
