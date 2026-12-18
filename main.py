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
from datetime import datetime
from kivy.utils import platform

# Onde fica o banco, Giovane - no celular tem que ser na pasta do app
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
    # Sobra do mês anterior, Giovane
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

class AbaContas(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=10, spacing=8, **kwargs)
        self._trocando_mes = False
        self.lbl_titulo = Label(text="Dezembro / 2026", font_size=22, bold=True, color=(0.3,0.7,0.3,1), size_hint_y=None, height=40)
        self.add_widget(self.lbl_titulo)
        self.lbl_total = Label(text="TOTAL QUE VOCÊ TEM: R$ 0,00", font_size=18, bold=True, size_hint_y=None, height=50)
        self.add_widget(self.lbl_total)
        self.lbl_sobra = Label(text="Sobra do mês anterior: R$ 0,00", font_size=15, size_hint_y=None, height=30)
        self.add_widget(self.lbl_sobra)
        self.lbl_resumo = Label(text="", font_size=15, size_hint_y=None, height=90)
        self.add_widget(self.lbl_resumo)
        # Salário
        box_sal = BoxLayout(size_hint_y=None, height=45, spacing=5)
        box_sal.add_widget(Label(text="Salário R$:", size_hint_x=0.4))
        self.entry_salario = TextInput(hint_text="Ex: 1900", input_filter="float", multiline=False)
        self.entry_salario.bind(text=self.ao_digitar_salario)
        box_sal.add_widget(self.entry_salario)
        self.add_widget(box_sal)
        # Nova conta
        self.add_widget(Label(text="Adicionar Conta:", bold=True, size_hint_y=None, height=30))
        self.entry_nome = TextInput(hint_text="Ex: Luz, Água, Pensão", multiline=False, size_hint_y=None, height=45)
        self.add_widget(self.entry_nome)
        self.entry_valor = TextInput(hint_text="Valor R$ - Ex: 150", input_filter="float", multiline=False, size_hint_y=None, height=45)
        self.add_widget(self.entry_valor)
        self.entry_venc = TextInput(hint_text="Vencimento - Ex: 20/12/2026", multiline=False, size_hint_y=None, height=45)
        self.add_widget(self.entry_venc)
        btn_add = Button(text="Adicionar Conta +", background_color=(0.2,0.7,0.2,1), size_hint_y=None, height=50)
        btn_add.bind(on_press=self.adicionar_conta)
        self.add_widget(btn_add)
        # Lista
        self.scroll = ScrollView()
        self.lista = BoxLayout(orientation="vertical", spacing=5, size_hint_y=None)
        self.lista.bind(minimum_height=self.lista.setter("height"))
        self.scroll.add_widget(self.lista)
        self.add_widget(self.scroll)
        self.atualizar()

    def ao_digitar_salario(self, instance, valor):
        # CORRIGIDO: agora salva na hora, Giovane
        if self._trocando_mes:
            return
        self.salvar_salario()
        self.atualizar()

    def salvar_salario(self):
        try:
            val = float(self.entry_salario.text.replace(",", ".") or 0)
        except:
            val = 0
        if val > 0:
            cur.execute("INSERT OR REPLACE INTO salarios (mes_ano, salario) VALUES (?,?)", (mes_ano_str(mes_atual[0], ano_atual[0]), val))
            conn.commit()

    def atualizar(self):
        m, a = mes_atual[0], ano_atual[0]
        self.lbl_titulo.text = f"{MESES[m-1]} / {a}"
        try:
            salario = float(self.entry_salario.text.replace(",", ".") or 0)
        except:
            salario = 0
        # CORRIGIDO: removido o recarregamento automático aqui
        # Ele impedia de apagar o salário para digitar outro
        # O salário do mês agora só é carregado em selecionar_mes()
        sobra = get_sobra(m, a)
        total = salario + sobra
        ma = mes_ano_str(m, a)
        pago = sum([x[0] for x in cur.execute("SELECT valor FROM contas WHERE pago=1 AND mes_ano=?", (ma,)).fetchall()])
        a_pagar = sum([x[0] for x in cur.execute("SELECT valor FROM contas WHERE pago=0 AND mes_ano=?", (ma,)).fetchall()])
        compras = get_compras(m, a)
        sobrou = total - pago - compras
        self.lbl_total.text = f"TOTAL QUE VOCÊ TEM: R$ {total:.2f}"
        self.lbl_sobra.text = f"Sobra do mês anterior: R$ {sobra:.2f}"
        self.lbl_resumo.text = f"A PAGAR: R$ {a_pagar:.2f}\nPAGO: R$ {pago:.2f}\nCompras: R$ {compras:.2f}\nSOBROU: R$ {sobrou:.2f}"
        self.lista.clear_widgets()
        rows = cur.execute("SELECT id, nome, vencimento, valor, pago FROM contas WHERE mes_ano=?", (ma,)).fetchall()
        for id_c, nome, venc, val, pago_flag in rows:
            box = BoxLayout(size_hint_y=None, height=60, spacing=5)
            box.add_widget(Label(text=f"{nome}\nVence {venc} - R$ {val:.2f}", halign="left"))
            btn_pago = Button(text="✅ PAGO" if pago_flag else "⏳ A PAGAR", size_hint_x=0.35)
            btn_pago.bind(on_press=lambda btn, cid=id_c, p=pago_flag: self.alternar_pago(cid, p))
            box.add_widget(btn_pago)
            btn_del = Button(text="🗑️", size_hint_x=0.15)
            btn_del.bind(on_press=lambda btn, cid=id_c, n=nome: self.excluir(cid, n))
            box.add_widget(btn_del)
            self.lista.add_widget(box)

    def adicionar_conta(self, btn):
        nome = self.entry_nome.text.strip()
        if not nome:
            return
        try:
            val = float(self.entry_valor.text.replace(",", ".") or 0)
        except:
            return
        if val <= 0:
            return
        venc = self.entry_venc.text.strip() or "20/12/2026"
        ma = mes_ano_str(mes_atual[0], ano_atual[0])
        cur.execute("INSERT INTO contas (nome, vencimento, valor, pago, mes_ano) VALUES (?,?,?,?,?)", (nome, venc, val, 0, ma))
        conn.commit()
        self.entry_nome.text = ""
        self.entry_valor.text = ""
        self.entry_venc.text = ""
        self.atualizar()

    def alternar_pago(self, cid, pago_atual):
        cur.execute("UPDATE contas SET pago=? WHERE id=?", (0 if pago_atual else 1, cid))
        conn.commit()
        self.atualizar()

    def excluir(self, cid, nome):
        cur.execute("DELETE FROM contas WHERE id=?", (cid,))
        conn.commit()
        self.atualizar()

class AbaCompras(BoxLayout):
    def __init__(self, aba_contas, **kwargs):
        super().__init__(orientation="vertical", padding=10, spacing=8, **kwargs)
        self.aba_contas = aba_contas
        self.add_widget(Label(text="🛒 Lista de Compras", font_size=20, bold=True, size_hint_y=None, height=40))
        self.entry_item = TextInput(hint_text="Ex: Arroz, Feijão", multiline=False, size_hint_y=None, height=45)
        self.add_widget(self.entry_item)
        self.entry_valor = TextInput(hint_text="Valor R$ - Ex: 22,50", input_filter="float", multiline=False, size_hint_y=None, height=45)
        self.add_widget(self.entry_valor)
        btn = Button(text="Adicionar Item + 🛒", background_color=(0.2,0.4,0.9,1), size_hint_y=None, height=50)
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
            box.add_widget(Label(text=f"{item} - R$ {val:.2f}"))
            btn = Button(text="✅ NO CESTINHO" if comprado else "🛒 AINDA NÃO", size_hint_x=0.4)
            btn.bind(on_press=lambda b, cid=id_c, c=comprado: self.alternar(cid, c))
            box.add_widget(btn)
            btn_del = Button(text="🗑️", size_hint_x=0.15)
            btn_del.bind(on_press=lambda b, cid=id_c: self.excluir(cid))
            box.add_widget(btn_del)
            self.lista.add_widget(box)

    def adicionar(self, btn):
        item = self.entry_item.text.strip()
        if not item:
            return
        try:
            val = float(self.entry_valor.text.replace(",", ".") or 0)
        except:
            return
        if val <= 0:
            return
        ma = mes_ano_str(mes_atual[0], ano_atual[0])
        # CORRIGIDO: compra nova entra como AINDA NÃO (0), não como já comprada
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
        root = BoxLayout(orientation="vertical")
        # Topo meses, Giovane
        topo = BoxLayout(size_hint_y=None, height=50, spacing=5, padding=5)
        self.btn_mes = Button(text="Dezembro / 2026")
        topo.add_widget(self.btn_mes)
        btn_ano_menos = Button(text="◀", size_hint_x=0.15)
        btn_ano_menos.bind(on_press=lambda b: self.mudar_ano(-1))
        topo.add_widget(btn_ano_menos)
        self.lbl_ano = Label(text="2026", bold=True)
        topo.add_widget(self.lbl_ano)
        btn_ano_mais = Button(text="▶", size_hint_x=0.15)
        btn_ano_mais.bind(on_press=lambda b: self.mudar_ano(1))
        topo.add_widget(btn_ano_mais)
        root.add_widget(topo)
        # Meses
        meses_box = BoxLayout(size_hint_y=None, height=45, spacing=2, padding=2)
        self.botoes_meses = []
        for i, nome in enumerate(MESES):
            b = Button(text=nome[:3], font_size=12)
            b.bind(on_press=lambda btn, mm=i+1: self.selecionar_mes(mm))
            meses_box.add_widget(b)
            self.botoes_meses.append(b)
        root.add_widget(meses_box)
        # Abas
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
        # Carrega o salário de Dezembro / 2026 na abertura
        sal = get_salario(mes_atual[0], ano_atual[0])
        if sal:
            self.aba_contas.entry_salario.text = str(sal)
            self.aba_contas.atualizar()
        return root

    def selecionar_mes(self, m):
        mes_atual[0] = m
        self.btn_mes.text = f"{MESES[m-1]} / {ano_atual[0]}"
        # CORRIGIDO: trava o auto-save enquanto troca o texto
        # Senão ele salvaria o salário do mês antigo no mês novo
        self.aba_contas._trocando_mes = True
        self.aba_contas.entry_salario.text = ""
        sal = get_salario(m, ano_atual[0])
        if sal:
            self.aba_contas.entry_salario.text = str(sal)
        self.aba_contas._trocando_mes = False
        self.aba_contas.atualizar()
        self.aba_compras.atualizar()

    def mudar_ano(self, delta):
        # Mudou o ano, já vai pra Janeiro, Giovane
        ano_atual[0] += delta
        self.lbl_ano.text = str(ano_atual[0])
        self.selecionar_mes(1)

if __name__ == "__main__":
    ADMApp().run()
