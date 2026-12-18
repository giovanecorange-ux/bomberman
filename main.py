# ADM Lar - Corange - Versão Celular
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
cur.execute("CREATE TABLE IF NOT EXISTS salarios (mes_ano TEXT PRIMARY KEY, salario REAL)")
conn.commit()

MESES = ["Janeiro","Fevereiro","Março","Abril","Maio","Junho","Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"]
mes_atual = [12]
ano_atual = [2026]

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
    return sum([x[0] for x in cur.execute("SELECT valor FROM contas WHERE pago=1 AND mes_ano=?", (ma,)).fetchall()])

def get_compras(m, a):
    ma = mes_ano_str(m,a)
    return sum([x[0] for x in cur.execute("SELECT valor FROM compras WHERE comprado=1 AND mes_ano=?", (ma,)).fetchall()])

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

# ================= CAMPOS COM MÁSCARA =================
class DinheiroInput(TextInput):
    def __init__(self, **kwargs):
        kwargs['input_filter'] = 'int'
        kwargs['multiline'] = False
        super().__init__(**kwargs)
        self._formatando = False
        self.bind(text=self.formatar)
    def formatar(self, instance, valor):
        if self._formatando:
            return
        numeros = ''.join([c for c in valor if c.isdigit()])
        if not numeros:
            return
        self._formatando = True
        try:
            numeros = numeros.lstrip('0') or '0'
            while len(numeros) < 3:
                numeros = '0' + numeros
            reais = numeros[:-2]
            centavos = numeros[-2:]
            reais_fmt = ''
            while len(reais) > 3:
                reais_fmt = '.' + reais[-3:] + reais_fmt
                reais = reais[:-3]
            reais_fmt = reais + reais_fmt
            novo = f"{reais_fmt},{centavos}"
            if self.text != novo:
                self.text = novo
                self.cursor = (len(self.text), 0)
        finally:
            self._formatando = False
    def get_valor_float(self):
        t = self.text.replace('.', '').replace(',', '.')
        try:
            return float(t) if t else 0.0
        except:
            return 0.0

class DataInput(TextInput):
    def __init__(self, **kwargs):
        kwargs['input_filter'] = 'int'
        kwargs['multiline'] = False
        super().__init__(**kwargs)
        self._formatando = False
        self.bind(text=self.formatar)
    def formatar(self, instance, valor):
        if self._formatando:
            return
        numeros = ''.join([c for c in valor if c.isdigit()])[:8]
        if not numeros:
            return
        self._formatando = True
        try:
            if len(numeros) <= 2:
                novo = numeros
            elif len(numeros) <= 4:
                novo = f"{numeros[:2]}/{numeros[2:]}"
            else:
                novo = f"{numeros[:2]}/{numeros[2:4]}/{numeros[4:]}"
            if self.text != novo:
                self.text = novo
                self.cursor = (len(self.text), 0)
        finally:
            self._formatando = False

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
        print(f"Alarme agendado: {nome} para {data_alarme}")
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
    rows = cur.execute("SELECT nome, vencimento, valor FROM contas WHERE pago=0").fetchall()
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
        super().__init__(orientation="vertical", padding=10, spacing=8, **kwargs)
        self._trocando_mes = False
        self._ja_apitou = False
        self.lbl_titulo = Label(text="Dezembro / 2026", font_size=22, bold=True, color=(0.3,0.7,0.3,1), size_hint_y=None, height=40)
        self.add_widget(self.lbl_titulo)
        self.lbl_alarme = Label(text="", font_size=15, bold=True, size_hint_y=None, height=40)
        self.add_widget(self.lbl_alarme)
        self.lbl_total = Label(text="TOTAL QUE VOCÊ TEM: R$ 0,00", font_size=18, bold=True, size_hint_y=None, height=50)
        self.add_widget(self.lbl_total)
        self.lbl_sobra = Label(text="Sobra do mês anterior: R$ 0,00", font_size=15, size_hint_y=None, height=30)
        self.add_widget(self.lbl_sobra)
        self.lbl_resumo = Label(text="", font_size=15, size_hint_y=None, height=90)
        self.add_widget(self.lbl_resumo)
        box_sal = BoxLayout(size_hint_y=None, height=45, spacing=5)
        box_sal.add_widget(Label(text="Salário R$:", size_hint_x=0.4))
        self.entry_salario = DinheiroInput(hint_text="Ex: 1.900,00")
        self.entry_salario.bind(text=self.ao_digitar_salario)
        box_sal.add_widget(self.entry_salario)
        self.add_widget(box_sal)
        self.add_widget(Label(text="Adicionar Conta:", bold=True, size_hint_y=None, height=30))
        self.entry_nome = TextInput(hint_text="Ex: Luz, Água, Pensão", multiline=False, size_hint_y=None, height=45)
        self.add_widget(self.entry_nome)
        self.entry_valor = DinheiroInput(hint_text="Valor R$ - só digita número")
        self.entry_valor.size_hint_y = None
        self.entry_valor.height = 45
        self.add_widget(self.entry_valor)
        self.entry_venc = DataInput(hint_text="Vencimento - só digita número")
        self.entry_venc.size_hint_y = None
        self.entry_venc.height = 45
        self.add_widget(self.entry_venc)
        btn_add = Button(text="Adicionar Conta +", background_color=(0.2,0.7,0.2,1), size_hint_y=None, height=50)
        btn_add.bind(on_press=self.adicionar_conta)
        self.add_widget(btn_add)
        self.scroll = ScrollView()
        self.lista = BoxLayout(orientation="vertical", spacing=5, size_hint_y=None)
        self.lista.bind(minimum_height=self.lista.setter("height"))
        self.scroll.add_widget(self.lista)
        self.add_widget(self.scroll)
        self.atualizar()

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
        self.lbl_titulo.text = f"{MESES[m-1]} / {a}"
        salario = self.entry_salario.get_valor_float() if hasattr(self.entry_salario, 'get_valor_float') else 0
        sobra = get_sobra(m, a)
        total = salario + sobra
        ma = mes_ano_str(m, a)
        pago = sum([x[0] for x in cur.execute("SELECT valor FROM contas WHERE pago=1 AND mes_ano=?", (ma,)).fetchall()])
        a_pagar = sum([x[0] for x in cur.execute("SELECT valor FROM contas WHERE pago=0 AND mes_ano=?", (ma,)).fetchall()])
        compras = get_compras(m, a)
        sobrou = total - pago - compras
        self.lbl_total.text = f"TOTAL QUE VOCÊ TEM: R$ {fmt_br(total)}"
        self.lbl_sobra.text = f"Sobra do mês anterior: R$ {fmt_br(sobra)}"
        self.lbl_resumo.text = f"A PAGAR: R$ {fmt_br(a_pagar)}\nPAGO: R$ {fmt_br(pago)}\nCompras: R$ {fmt_br(compras)}\nSOBROU: R$ {fmt_br(sobrou)}"
        hoje = datetime.now().date()
        amanha = hoje + timedelta(days=1)
        alarmes = []
        for nome_c, venc_c, val_c in cur.execute("SELECT nome, vencimento, valor FROM contas WHERE pago=0").fetchall():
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
            self.lbl_alarme.height = 40 * len(alarmes[:2])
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
            box = BoxLayout(size_hint_y=None, height=60, spacing=5)
            box.add_widget(Label(text=f"{nome}\nVence {venc} - R$ {fmt_br(val)}", halign="left"))
            btn_pago = Button(text="PAGO" if pago_flag else "A PAGAR", size_hint_x=0.35)
            btn_pago.bind(on_press=lambda btn, cid=id_c, p=pago_flag, n=nome, v=venc: self.alternar_pago(cid, p, n, v))
            box.add_widget(btn_pago)
            btn_del = Button(text="X", size_hint_x=0.15)
            btn_del.bind(on_press=lambda btn, cid=id_c, n=nome, v=venc: self.excluir(cid, n, v))
            box.add_widget(btn_del)
            self.lista.add_widget(box)

    def adicionar_conta(self, btn):
        nome = self.entry_nome.text.strip()
        if not nome:
            return
        val = self.entry_valor.get_valor_float()
        if val <= 0:
            return
        venc = self.entry_venc.text.strip() or "20/12/2026"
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
        if novo == 1:
            cancelar_alarme(nome, venc)
        else:
            r = cur.execute("SELECT valor FROM contas WHERE id=?", (cid,)).fetchone()
            if r:
                agendar_alarme(nome, venc, r[0])
        self._ja_apitou = False
        self.atualizar()

    def excluir(self, cid, nome="", venc=""):
        cur.execute("DELETE FROM contas WHERE id=?", (cid,))
        conn.commit()
        cancelar_alarme(nome, venc)
        self.atualizar()

class AbaCompras(BoxLayout):
    def __init__(self, aba_contas, **kwargs):
        super().__init__(orientation="vertical", padding=10, spacing=8, **kwargs)
        self.aba_contas = aba_contas
        self.add_widget(Label(text="Lista de Compras", font_size=20, bold=True, size_hint_y=None, height=40))
        self.entry_item = TextInput(hint_text="Ex: Arroz, Feijão", multiline=False, size_hint_y=None, height=45)
        self.add_widget(self.entry_item)
        self.entry_valor = DinheiroInput(hint_text="Valor R$ - só digita número")
        self.entry_valor.size_hint_y = None
        self.entry_valor.height = 45
        self.add_widget(self.entry_valor)
        btn = Button(text="Adicionar Item +", background_color=(0.2,0.4,0.9,1), size_hint_y=None, height=50)
        btn.bind(on_press=self.adicionar)
        self.add_widget(btn)
        self.scroll = ScrollView()
        self.lista = BoxLayout(orientation="vertical", spacing=5, size_hint_y=None)
        self.lista.bind(minimum_height=self.lista.setter("height"))
        self.scroll.add_widget(self.lista)
        self.add_widget(self.scroll)
        self.atualizar()

    def atualizar(self):
        self.lista.clear_widgets()
        ma = mes_ano_str(mes_atual[0], ano_atual[0])
        rows = cur.execute("SELECT id, item, valor, comprado FROM compras WHERE mes_ano=?", (ma,)).fetchall()
        for id_c, item, val, comprado in rows:
            box = BoxLayout(size_hint_y=None, height=60, spacing=5)
            box.add_widget(Label(text=f"{item} - R$ {fmt_br(val)}"))
            btn = Button(text="NO CESTINHO" if comprado else "AINDA NAO", size_hint_x=0.4)
            btn.bind(on_press=lambda b, cid=id_c, c=comprado: self.alternar(cid, c))
            box.add_widget(btn)
            btn_del = Button(text="X", size_hint_x=0.15)
            btn_del.bind(on_press=lambda b, cid=id_c: self.excluir(cid))
            box.add_widget(btn_del)
            self.lista.add_widget(box)

    def adicionar(self, btn):
        item = self.entry_item.text.strip()
        if not item:
            return
        val = self.entry_valor.get_valor_float()
        if val <= 0:
            return
        ma = mes_ano_str(mes_atual[0], ano_atual[0])
        cur.execute("INSERT INTO compras (item, valor, comprado, mes_ano) VALUES (?,?,0,?)", (item, val, ma))
        conn.commit()
        self.entry_item.text = ""
        self.entry_valor.text = ""
        self.atualizar()
        self.aba_contas.atualizar()

    def alternar(self, cid, comprado):
        cur.execute("UPDATE compras SET comprado=? WHERE id=?", (0 if comprado else 1, cid))
        conn.commit()
        self.atualizar()
        self.aba_contas.atualizar()

    def excluir(self, cid):
        cur.execute("DELETE FROM compras WHERE id=?", (cid,))
        conn.commit()
        self.atualizar()
        self.aba_contas.atualizar()

class ADMApp(App):
    def build(self):
        self.title = "ADM Lar - Corange"
        pedir_permissao_notificacao()
        root = BoxLayout(orientation="vertical")
        topo = BoxLayout(size_hint_y=None, height=50, spacing=5, padding=5)
        self.btn_mes = Button(text="Dezembro / 2026")
        topo.add_widget(self.btn_mes)
        btn_ano_menos = Button(text="<", font_size=28, bold=True, size_hint_x=0.18, background_color=(0.2,0.6,0.2,1))
        btn_ano_menos.bind(on_press=lambda b: self.mudar_ano(-1))
        topo.add_widget(btn_ano_menos)
        self.lbl_ano = Label(text="2026", bold=True, font_size=20)
        topo.add_widget(self.lbl_ano)
        btn_ano_mais = Button(text=">", font_size=28, bold=True, size_hint_x=0.18, background_color=(0.2,0.6,0.2,1))
        btn_ano_mais.bind(on_press=lambda b: self.mudar_ano(1))
        topo.add_widget(btn_ano_mais)
        root.add_widget(topo)
        meses_box = BoxLayout(size_hint_y=None, height=45, spacing=2, padding=2)
        self.botoes_meses = []
        for i, nome in enumerate(MESES):
            b = Button(text=nome[:3], font_size=12)
            b.bind(on_press=lambda btn, mm=i+1: self.selecionar_mes(mm))
            meses_box.add_widget(b)
            self.botoes_meses.append(b)
        root.add_widget(meses_box)
        self.aba_contas = AbaContas()
        self.aba_compras = AbaCompras(self.aba_contas)
        tabs = TabbedPanel(do_default_tab=False)
        tab1 = TabbedPanelItem(text="1 - Contas")
        tab1.add_widget(self.aba_contas)
        tabs.add_widget(tab1)
        tab2 = TabbedPanelItem(text="2 - Compras")
        tab2.add_widget(self.aba_compras)
        tabs.add_widget(tab2)
        root.add_widget(tabs)
        sal = get_salario(mes_atual[0], ano_atual[0])
        if sal:
            self.aba_contas._trocando_mes = True
            self.aba_contas.entry_salario.text = fmt_br(sal)
            self.aba_contas._trocando_mes = False
            self.aba_contas.atualizar()
        verificar_alarmes_ao_abrir()
        return root

    def selecionar_mes(self, m):
        mes_atual[0] = m
        self.btn_mes.text = f"{MESES[m-1]} / {ano_atual[0]}"
        self.aba_contas._trocando_mes = True
        self.aba_contas.entry_salario.text = ""
        sal = get_salario(m, ano_atual[0])
        if sal:
            self.aba_contas.entry_salario.text = fmt_br(sal)
        self.aba_contas._trocando_mes = False
        self.aba_contas.atualizar()
        self.aba_compras.atualizar()

    def mudar_ano(self, delta):
        ano_atual[0] += delta
        self.lbl_ano.text = str(ano_atual[0])
        self.selecionar_mes(1)

if __name__ == "__main__":
    ADMApp().run()
