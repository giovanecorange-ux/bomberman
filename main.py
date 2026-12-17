import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
import os

conn = sqlite3.connect("banco.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS contas (id INTEGER PRIMARY KEY, nome TEXT, vencimento TEXT, valor REAL, pago INTEGER, data_cadastro TEXT, mes_ano TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS compras (id INTEGER PRIMARY KEY, item TEXT, valor REAL, data_cadastro TEXT, comprado INTEGER DEFAULT 0, mes_ano TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS config (chave TEXT PRIMARY KEY, valor TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS salarios (mes_ano TEXT PRIMARY KEY, salario REAL)")
conn.commit()
try:
    cur.execute("ALTER TABLE contas ADD COLUMN mes_ano TEXT")
    conn.commit()
except: pass
try:
    cur.execute("ALTER TABLE compras ADD COLUMN mes_ano TEXT")
    conn.commit()
except: pass
try:
    cur.execute("ALTER TABLE compras ADD COLUMN comprado INTEGER DEFAULT 0")
    conn.commit()
except: pass

mes_atual = [12]
ano_atual = [2026]
MESES = ["Janeiro","Fevereiro","Março","Abril","Maio","Junho","Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"]
trocando_mes = [False]

def mes_ano_str(m, a):
    return f"{m:02d}/{a}"

def mes_anterior(m, a):
    if m == 1:
        return 12, a-1
    return m-1, a

def get_salario_mes(m, a):
    r = cur.execute("SELECT salario FROM salarios WHERE mes_ano=?", (mes_ano_str(m,a),)).fetchone()
    if r and float(r[0]) != 0:
        return float(r[0])
    return 0.0

def get_total_compras_mes(m, a):
    ma_str = mes_ano_str(m, a)
    if m == 12 and a == 2026:
        return sum([r[0] for r in cur.execute("SELECT valor FROM compras WHERE comprado=1 AND (mes_ano=? OR mes_ano IS NULL OR mes_ano='')", (ma_str,)).fetchall()])
    return sum([r[0] for r in cur.execute("SELECT valor FROM compras WHERE comprado=1 AND mes_ano=?", (ma_str,)).fetchall()])

def get_pago_mes(m, a):
    ma_str = mes_ano_str(m, a)
    if m == 12 and a == 2026:
        return sum([r[0] for r in cur.execute("SELECT valor FROM contas WHERE pago=1 AND (mes_ano=? OR mes_ano IS NULL OR mes_ano='')", (ma_str,)).fetchall()])
    return sum([r[0] for r in cur.execute("SELECT valor FROM contas WHERE pago=1 AND mes_ano=?", (ma_str,)).fetchall()])

def get_sobra_mes(m, a):
    ma, aa = mes_anterior(m, a)
    if aa < 2026 or (aa == 2026 and ma < 12):
        return 0
    sobra = 0
    cur_m, cur_a = 12, 2026
    for _ in range(120):
        salario_cur = get_salario_mes(cur_m, cur_a)
        if salario_cur > 0:
            sobra = sobra + salario_cur - get_pago_mes(cur_m, cur_a) - get_total_compras_mes(cur_m, cur_a)
            if sobra < 0:
                sobra = 0
        if cur_m == ma and cur_a == aa:
            break
        if cur_m == 12:
            cur_m = 1
            cur_a += 1
        else:
            cur_m += 1
    return sobra

janela = tk.Tk()
janela.title("ADM Lar - Corange")
janela.geometry("580x850")
janela.configure(bg="white")

# ===== ÍCONE CORRIGIDO, GIOVANE - procura na pasta do programa e usa .ico =====
PASTA_DO_PROGRAMA = os.path.dirname(os.path.abspath(__file__))
icone_img = None
try:
    caminho_ico = os.path.join(PASTA_DO_PROGRAMA, "icone.ico")
    if os.path.exists(caminho_ico):
        janela.iconbitmap(caminho_ico)
except:
    pass
try:
    caminho_png = os.path.join(PASTA_DO_PROGRAMA, "icone.png")
    if os.path.exists(caminho_png):
        icone_img = tk.PhotoImage(file=caminho_png)
        janela.iconphoto(True, icone_img)
except:
    pass

def aplicar_icone(janela_nova):
    try:
        if icone_img is not None:
            janela_nova.iconphoto(False, icone_img)
    except:
        pass

frame_topo_meses = tk.Frame(janela, bg="#333333", padx=5, pady=5)
frame_topo_meses.pack(fill="x")
tk.Label(frame_topo_meses, text="📅 MÊS:", font=("Arial", 11, "bold"), fg="white", bg="#333333").pack(side="left")
frame_ano = tk.Frame(frame_topo_meses, bg="#333333")
frame_ano.pack(side="right")
btn_ano_menos = tk.Button(frame_ano, text="◀", bg="white", command=lambda: mudar_ano(-1))
btn_ano_menos.pack(side="left")
lbl_ano = tk.Label(frame_ano, text="2026", font=("Arial", 12, "bold"), fg="white", bg="#333333", width=6)
lbl_ano.pack(side="left")
btn_ano_mais = tk.Button(frame_ano, text="▶", bg="white", command=lambda: mudar_ano(1))
btn_ano_mais.pack(side="left")

frame_meses = tk.Frame(janela, bg="#EEEEEE", padx=5, pady=5)
frame_meses.pack(fill="x")
botoes_mes = []
def criar_botoes_mes():
    for w in frame_meses.winfo_children():
        w.destroy()
    botoes_mes.clear()
    for i, nome in enumerate(MESES):
        m = i+1
        cor = "#4CAF50" if m == mes_atual[0] else "white"
        cor_texto = "white" if m == mes_atual[0] else "black"
        b = tk.Button(frame_meses, text=nome[:3], width=5, bg=cor, fg=cor_texto, font=("Arial", 9, "bold"), command=lambda mm=m: selecionar_mes(mm))
        b.pack(side="left", padx=2)
        botoes_mes.append(b)

def selecionar_mes(m):
    trocando_mes[0] = True
    mes_atual[0] = m
    lbl_ano.config(text=str(ano_atual[0]))
    criar_botoes_mes()
    try:
        entry_mes.delete(0, tk.END)
        entry_mes.insert(0, f"{m:02d}")
        entry_ano.delete(0, tk.END)
        entry_ano.insert(0, str(ano_atual[0]))
    except:
        pass
    salario = get_salario_mes(m, ano_atual[0])
    entry_salario.delete(0, tk.END)
    if salario:
        entry_salario.insert(0, str(salario))
    carregar_contas()
    carregar_compras()
    trocando_mes[0] = False

def mudar_ano(delta):
    ano_atual[0] += delta
    lbl_ano.config(text=str(ano_atual[0]))
    mes_atual[0] = 1
    selecionar_mes(1)

def zerar_todos_os_dados():
    if not messagebox.askyesno("ZERAR TUDO?", "Tem certeza que quer apagar TUDO?\n\n- Todas as contas\n- Todas as compras\n- Todos os salários\n\nNão tem como voltar!"):
        return
    if not messagebox.askyesno("Confirma mesmo?", "Última chance, Giovane!\nApagar TUDO mesmo e começar do zero?"):
        return
    cur.execute("DELETE FROM contas")
    cur.execute("DELETE FROM compras")
    cur.execute("DELETE FROM salarios")
    cur.execute("DELETE FROM config")
    conn.commit()
    entry_salario.delete(0, tk.END)
    mes_atual[0] = 12
    ano_atual[0] = 2026
    lbl_ano.config(text="2026")
    criar_botoes_mes()
    carregar_contas()
    carregar_compras()
    messagebox.showinfo("Pronto!", "Memória do ADM Lar apagada! ✅\nPode começar do zero.")

notebook = ttk.Notebook(janela)
notebook.pack(fill="both", expand=True, padx=5, pady=5)
aba_contas = tk.Frame(notebook, bg="white")
aba_compras = tk.Frame(notebook, bg="white")
aba_config = tk.Frame(notebook, bg="white")
notebook.add(aba_contas, text="  1 - Contas  ")
notebook.add(aba_compras, text="  2 - Compras  ")
notebook.add(aba_config, text="  3 - Configurações  ")

canvas = tk.Canvas(aba_contas, bg="white")
scrollbar = ttk.Scrollbar(aba_contas, orient="vertical", command=canvas.yview)
scroll_frame = tk.Frame(canvas, bg="white")
scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)
canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")
def rolar(event):
    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
canvas.bind_all("<MouseWheel>", rolar)

lbl_mes_titulo = tk.Label(scroll_frame, text="Dezembro / 2026", font=("Arial", 16, "bold"), bg="white", fg="#4CAF50")
lbl_mes_titulo.pack(pady=5)
tk.Label(scroll_frame, text="ADM Lar - Minhas Contas", font=("Arial", 14, "bold"), bg="white").pack()
lbl_alarme = tk.Label(scroll_frame, text="", font=("Arial", 11, "bold"), bg="white", wraplength=460, justify="left")
lbl_alarme.pack(pady=5)

frame_salario = tk.Frame(scroll_frame, bg="white"); frame_salario.pack(pady=5)
tk.Label(frame_salario, text="💰 Salário desse mês R$:", font=("Arial", 11, "bold"), bg="white").pack(side="left")
entry_salario = tk.Entry(frame_salario, width=15, font=("Arial", 12))
entry_salario.pack(side="left", padx=5)

frame_resumo = tk.Frame(scroll_frame, bg="#E8F5E9", padx=10, pady=10); frame_resumo.pack(fill="x", padx=10, pady=5)
lbl_sobra_anterior = tk.Label(frame_resumo, text="Sobra do mês anterior: R$ 0,00", font=("Arial", 11, "bold"), fg="#6A1B9A", bg="#E8F5E9", anchor="w"); lbl_sobra_anterior.pack(fill="x")
lbl_total_rendimento = tk.Label(frame_resumo, text="TOTAL QUE VOCÊ TEM: R$ 0,00", font=("Arial", 13, "bold"), fg="black", bg="#FFF9C4", anchor="w"); lbl_total_rendimento.pack(fill="x", pady=3)
lbl_a_pagar = tk.Label(frame_resumo, text="A PAGAR: R$ 0,00", font=("Arial", 12, "bold"), fg="red", bg="#E8F5E9", anchor="w"); lbl_a_pagar.pack(fill="x")
lbl_pago = tk.Label(frame_resumo, text="PAGO: R$ 0,00", font=("Arial", 12, "bold"), fg="green", bg="#E8F5E9", anchor="w"); lbl_pago.pack(fill="x")
lbl_total = tk.Label(frame_resumo, text="Total Contas: R$ 0,00", font=("Arial", 11), bg="#E8F5E9", anchor="w"); lbl_total.pack(fill="x")
lbl_total_compras_resumo = tk.Label(frame_resumo, text="Compras no Mercado: R$ 0,00", font=("Arial", 11, "bold"), fg="#FF6D00", bg="#E8F5E9", anchor="w"); lbl_total_compras_resumo.pack(fill="x")
lbl_sobrou = tk.Label(frame_resumo, text="SOBROU PRA PRÓXIMO MÊS: R$ 0,00", font=("Arial", 13, "bold"), fg="blue", bg="#E8F5E9", anchor="w"); lbl_sobrou.pack(fill="x")

def salvar_salario(event=None):
    if trocando_mes[0]:
        return
    try: val = float(entry_salario.get().replace(",", ".") or 0)
    except: val = 0
    if val <= 0:
        return
    ma = mes_ano_str(mes_atual[0], ano_atual[0])
    cur.execute("INSERT OR REPLACE INTO salarios (mes_ano, salario) VALUES (?,?)", (ma, val))
    conn.commit(); atualizar_resumo()
entry_salario.bind("<FocusOut>", salvar_salario)
entry_salario.bind("<Return>", salvar_salario)
entry_salario.bind("<KeyRelease>", lambda e: atualizar_resumo())

def atualizar_resumo():
    m = mes_atual[0]; a = ano_atual[0]
    ma = mes_ano_str(m, a)
    lbl_mes_titulo.config(text=f"{MESES[m-1]} / {a}")
    try: salario = float(entry_salario.get().replace(",", ".") or 0)
    except: salario = 0
    sobra_ant = get_sobra_mes(m, a)
    total_pago = sum([r[0] for r in cur.execute("SELECT valor FROM contas WHERE pago=1 AND mes_ano=?", (ma,)).fetchall()])
    total_a_pagar = sum([r[0] for r in cur.execute("SELECT valor FROM contas WHERE pago=0 AND mes_ano=?", (ma,)).fetchall()])
    if m == 12 and a == 2026:
        total_pago += sum([r[0] for r in cur.execute("SELECT valor FROM contas WHERE pago=1 AND (mes_ano IS NULL OR mes_ano='')").fetchall()])
        total_a_pagar += sum([r[0] for r in cur.execute("SELECT valor FROM contas WHERE pago=0 AND (mes_ano IS NULL OR mes_ano='')").fetchall()])
    total_geral = total_pago + total_a_pagar
    total_compras = get_total_compras_mes(m, a)
    total_rendimento = salario + sobra_ant
    sobrou = total_rendimento - total_pago - total_compras
    lbl_sobra_anterior.config(text=f"Sobra do mês anterior: R$ {sobra_ant:.2f}")
    # CORRIGIDO, GIOVANE: só o total, sem a frase (Salário + Sobra)
    lbl_total_rendimento.config(text=f"TOTAL QUE VOCÊ TEM: R$ {total_rendimento:.2f}")
    lbl_a_pagar.config(text=f"A PAGAR: R$ {total_a_pagar:.2f}")
    lbl_pago.config(text=f"PAGO: R$ {total_pago:.2f}")
    lbl_total.config(text=f"Total Contas: R$ {total_geral:.2f}")
    lbl_total_compras_resumo.config(text=f"Compras no Mercado: R$ {total_compras:.2f}")
    lbl_sobrou.config(text=f"SOBROU PRA PRÓXIMO MÊS: R$ {sobrou:.2f}", fg="red" if sobrou < 0 else "blue")

def verificar_alarmes():
    hoje = date.today()
    ma = mes_ano_str(mes_atual[0], ano_atual[0])
    vencidas=[]; vence_hoje=[]; vence_amanha=[]
    for row in cur.execute("SELECT * FROM contas WHERE pago=0 AND (mes_ano=? OR mes_ano IS NULL OR mes_ano='')", (ma,)).fetchall():
        id, nome, venc, val, pago, data = row[0], row[1], row[2], row[3], row[4], row[5]
        try:
            if "/" in str(venc):
                partes = str(venc).split("/")
                data_venc = date(int(partes[2]) if len(partes)>2 else hoje.year, int(partes[1]) if len(partes)>1 else hoje.month, int(partes[0]))
                diff = (data_venc - hoje).days
            else:
                diff = int(venc) - hoje.day
        except: continue
        if diff < 0: vencidas.append(f"{nome} - Venceu {venc} - R$ {val:.2f}")
        elif diff == 0: vence_hoje.append(f"{nome} - Vence HOJE {venc} - R$ {val:.2f}")
        elif diff == 1: vence_amanha.append(f"{nome} - Vence AMANHÃ {venc} - R$ {val:.2f}")
    if vencidas or vence_hoje:
        lbl_alarme.config(text="⚠️ ATENÇÃO! Contas vencendo:\n" + "\n".join(vencidas + vence_hoje), fg="red")
    elif vence_amanha:
        lbl_alarme.config(text="🔔 Aviso: Vence amanhã:\n" + "\n".join(vence_amanha), fg="#B8860B")
    else:
        lbl_alarme.config(text="✅ Tudo em dia! Nenhuma conta vencendo.", fg="green")

tk.Label(scroll_frame, text="Adicionar Conta:", font=("Arial", 11, "bold"), bg="white").pack(pady=(10,0))
contas_prontas = ["Luz", "Água", "Internet", "Celular", "Academia", "Escola", "Faculdade", "Cartão de Crédito", "Aluguel", "Plano de Saúde"]
combo_conta = ttk.Combobox(scroll_frame, values=contas_prontas, width=40); combo_conta.pack(pady=2); combo_conta.set("Escolha uma conta...")
tk.Label(scroll_frame, text="Ou digite uma conta nova aqui (ex: Pensão):", font=("Arial", 10), bg="white").pack(pady=(5,0))
entry_nova_conta = tk.Entry(scroll_frame, width=40, font=("Arial", 11)); entry_nova_conta.pack(pady=2)
tk.Label(scroll_frame, text="Vencimento:", font=("Arial", 11, "bold"), bg="white").pack(pady=(5,0))
frame_data = tk.Frame(scroll_frame, bg="white"); frame_data.pack(pady=2)
entry_dia = tk.Entry(frame_data, width=4, font=("Arial", 12), justify="center"); entry_dia.pack(side="left"); entry_dia.insert(0, "20")
tk.Label(frame_data, text=" / ", font=("Arial", 14, "bold"), bg="white").pack(side="left")
entry_mes = tk.Entry(frame_data, width=4, font=("Arial", 12), justify="center"); entry_mes.pack(side="left"); entry_mes.insert(0, str(mes_atual[0]))
tk.Label(frame_data, text=" / ", font=("Arial", 14, "bold"), bg="white").pack(side="left")
entry_ano = tk.Entry(frame_data, width=6, font=("Arial", 12), justify="center"); entry_ano.pack(side="left"); entry_ano.insert(0, "2026")
tk.Label(frame_data, text="   Dia / Mês / Ano", font=("Arial", 9), fg="grey", bg="white").pack(side="left", padx=5)
frame_valor = tk.Frame(scroll_frame, bg="white"); frame_valor.pack(pady=5)
tk.Label(frame_valor, text="Valor R$:", bg="white", font=("Arial", 11, "bold")).pack(side="left")
entry_valor_conta = tk.Entry(frame_valor, width=15, font=("Arial", 12)); entry_valor_conta.pack(side="left", padx=5)

def excluir_conta(conta_id, nome):
    if messagebox.askyesno("Excluir", f"Excluir a conta '{nome}'?"):
        cur.execute("DELETE FROM contas WHERE id=?", (conta_id,)); conn.commit(); carregar_contas()
def editar_conta(conta_id, nome_atual, venc_atual, valor_atual, pago_atual):
    top = tk.Toplevel(janela); top.title("Editar Conta"); top.geometry("350x350"); top.configure(bg="white")
    aplicar_icone(top)
    tk.Label(top, text=f"Editar: {nome_atual}", font=("Arial", 13, "bold"), bg="white").pack(pady=10)
    tk.Label(top, text="Nome:", bg="white").pack()
    e_nome = tk.Entry(top, width=35, font=("Arial", 11)); e_nome.insert(0, nome_atual); e_nome.pack(pady=2)
    tk.Label(top, text="Vencimento (DD/MM/AAAA):", bg="white").pack()
    e_venc = tk.Entry(top, width=35, font=("Arial", 11)); e_venc.insert(0, venc_atual); e_venc.pack(pady=2)
    tk.Label(top, text="Valor R$:", bg="white").pack()
    e_valor = tk.Entry(top, width=35, font=("Arial", 11)); e_valor.insert(0, str(valor_atual)); e_valor.pack(pady=2)
    var_pago = tk.BooleanVar(value=bool(pago_atual))
    tk.Checkbutton(top, text="Já foi PAGO?", variable=var_pago, bg="white", font=("Arial", 11, "bold")).pack(pady=10)
    def salvar_edicao():
        try: novo_valor = float(e_valor.get().replace(",", ".") or 0)
        except: messagebox.showwarning("Erro", "Valor inválido!"); return
        cur.execute("UPDATE contas SET nome=?, vencimento=?, valor=?, pago=? WHERE id=?", (e_nome.get(), e_venc.get(), novo_valor, 1 if var_pago.get() else 0, conta_id))
        conn.commit(); top.destroy(); carregar_contas()
    tk.Button(top, text="Salvar Alteração ✅", bg="green", fg="white", font=("Arial", 11, "bold"), command=salvar_edicao).pack(pady=10)
    tk.Button(top, text="Cancelar", command=top.destroy).pack()
def alternar_pago(conta_id, pago_atual):
    novo = 0 if pago_atual else 1
    cur.execute("UPDATE contas SET pago=? WHERE id=?", (novo, conta_id)); conn.commit(); carregar_contas()

tk.Label(scroll_frame, text="Minhas Contas desse mês:", font=("Arial", 10, "bold"), bg="white").pack(pady=(10,0))
frame_lista = tk.Frame(scroll_frame, bg="white"); frame_lista.pack(fill="both", expand=True, padx=8)
def carregar_contas():
    for w in frame_lista.winfo_children(): w.destroy()
    ma = mes_ano_str(mes_atual[0], ano_atual[0])
    if mes_atual[0] == 12 and ano_atual[0] == 2026:
        rows = cur.execute("SELECT * FROM contas WHERE mes_ano=? OR mes_ano IS NULL OR mes_ano=''", (ma,)).fetchall()
    else:
        rows = cur.execute("SELECT * FROM contas WHERE mes_ano=?", (ma,)).fetchall()
    for row in rows:
        id, nome, venc, val, pago = row[0], row[1], row[2], row[3], row[4]
        caixa = tk.Frame(frame_lista, bg="#F5F5F5", relief="solid", bd=1, padx=8, pady=5); caixa.pack(fill="x", pady=4)
        topo = tk.Frame(caixa, bg="#F5F5F5"); topo.pack(fill="x")
        tk.Label(topo, text=f"{nome} - Vence {venc} - R$ {val:.2f}", font=("Arial", 11, "bold"), bg="#F5F5F5", anchor="w").pack(side="left")
        tk.Button(topo, text="✏️", command=lambda cid=id, n=nome, v=venc, vl=val, p=pago: editar_conta(cid, n, v, vl, p)).pack(side="right", padx=2)
        tk.Button(topo, text="🗑️", command=lambda cid=id, n=nome: excluir_conta(cid, n)).pack(side="right", padx=2)
        if pago:
            tk.Button(caixa, text="✅ PAGO - Clique para voltar para A PAGAR", bg="green", fg="white", font=("Arial", 10, "bold"), command=lambda cid=id, p=pago: alternar_pago(cid, p)).pack(fill="x", pady=3)
        else:
            tk.Button(caixa, text="⏳ A PAGAR - Clique para dar como PAGO", bg="red", fg="white", font=("Arial", 10, "bold"), command=lambda cid=id, p=pago: alternar_pago(cid, p)).pack(fill="x", pady=3)
    atualizar_resumo(); verificar_alarmes()
def adicionar_conta():
    nome_nova = entry_nova_conta.get().strip()
    nome = nome_nova if nome_nova else combo_conta.get()
    if not nome or nome == "Escolha uma conta...":
        messagebox.showwarning("Atenção", "Escolha uma conta ou digite uma nova, ex: Pensão"); return
    if not entry_valor_conta.get().strip():
        messagebox.showwarning("Atenção", "Você esqueceu de botar o VALOR!"); return
    vencimento_completo = f"{entry_dia.get().zfill(2)}/{entry_mes.get().zfill(2)}/{entry_ano.get()}"
    try: valor = float(entry_valor_conta.get().replace(",", ".") or 0)
    except: messagebox.showwarning("Erro", "Valor inválido!"); return
    if valor <= 0:
        messagebox.showwarning("Atenção", "Valor tem que ser maior que zero!"); return
    ma = mes_ano_str(mes_atual[0], ano_atual[0])
    cur.execute("INSERT INTO contas (nome, vencimento, valor, pago, data_cadastro, mes_ano) VALUES (?,?,?,?,?,?)", (nome, vencimento_completo, valor, 0, datetime.now().strftime("%d/%m/%Y"), ma))
    conn.commit()
    combo_conta.set("Escolha uma conta..."); entry_nova_conta.delete(0, tk.END); entry_valor_conta.delete(0, tk.END)
    carregar_contas(); janela.after(100, lambda: canvas.yview_moveto(1.0))
frame_botoes = tk.Frame(scroll_frame, bg="white"); frame_botoes.pack(pady=8)
tk.Button(frame_botoes, text="Adicionar Conta +", bg="green", fg="white", font=("Arial", 11, "bold"), command=adicionar_conta).pack(side="left", padx=5)

canvas2 = tk.Canvas(aba_compras, bg="white")
scroll2 = ttk.Scrollbar(aba_compras, orient="vertical", command=canvas2.yview)
scroll_frame2 = tk.Frame(canvas2, bg="white")
scroll_frame2.bind("<Configure>", lambda e: canvas2.configure(scrollregion=canvas2.bbox("all")))
canvas2.create_window((0, 0), window=scroll_frame2, anchor="nw")
canvas2.configure(yscrollcommand=scroll2.set)
canvas2.pack(side="left", fill="both", expand=True)
scroll2.pack(side="right", fill="y")
tk.Label(scroll_frame2, text="🛒 Lista de Compras - No Mercado", font=("Arial", 16, "bold"), bg="white").pack(pady=12)
tk.Label(scroll_frame2, text="Cada mês tem sua lista.\nJaneiro 2027 começa vazia.", font=("Arial", 10), bg="white", fg="grey", justify="center").pack()
frame_compra = tk.Frame(scroll_frame2, bg="white"); frame_compra.pack(pady=10)
entry_item = tk.Entry(frame_compra, width=28, font=("Arial", 12)); entry_item.pack(side="left", padx=2); entry_item.insert(0, "Ex: Arroz, Feijão")
entry_valor_compra = tk.Entry(frame_compra, width=10, font=("Arial", 12)); entry_valor_compra.pack(side="left", padx=2); entry_valor_compra.insert(0, "Valor")
tk.Button(scroll_frame2, text="Adicionar Item + 🛒", bg="blue", fg="white", font=("Arial", 12, "bold"), command=lambda: adicionar_compra()).pack(pady=5)
lbl_total_compras = tk.Label(scroll_frame2, text="Total no Cestinho: R$ 0,00", font=("Arial", 14, "bold"), fg="blue", bg="white"); lbl_total_compras.pack(pady=5)
lbl_total_compras_comprado = tk.Label(scroll_frame2, text="Já comprado e descontado do salário: R$ 0,00", font=("Arial", 11, "bold"), fg="green", bg="white"); lbl_total_compras_comprado.pack()
frame_lista_compras = tk.Frame(scroll_frame2, bg="white"); frame_lista_compras.pack(fill="both", expand=True, padx=10)

def excluir_compra(compra_id, item):
    if messagebox.askyesno("Excluir", f"Excluir '{item}' da lista?"):
        cur.execute("DELETE FROM compras WHERE id=?", (compra_id,)); conn.commit(); carregar_compras(); carregar_contas()
def alternar_comprado(compra_id, comprado_atual):
    novo = 0 if comprado_atual else 1
    cur.execute("UPDATE compras SET comprado=? WHERE id=?", (novo, compra_id)); conn.commit(); carregar_compras(); carregar_contas()
def editar_preco_compra(compra_id, item_atual, valor_atual):
    top = tk.Toplevel(janela); top.title("Mudar Preço"); top.geometry("350x250"); top.configure(bg="white")
    aplicar_icone(top)
    tk.Label(top, text=f"{item_atual}", font=("Arial", 14, "bold"), bg="white").pack(pady=10)
    tk.Label(top, text="Preço antigo:", bg="white").pack()
    tk.Label(top, text=f"R$ {valor_atual:.2f}", font=("Arial", 12), bg="white").pack()
    tk.Label(top, text="Novo preço que achou no mercado:", bg="white", font=("Arial", 11, "bold")).pack(pady=(10,2))
    e_valor = tk.Entry(top, width=20, font=("Arial", 14), justify="center"); e_valor.insert(0, str(valor_atual)); e_valor.pack(pady=5)
    def salvar():
        try: novo = float(e_valor.get().replace(",", ".") or 0)
        except: messagebox.showwarning("Erro", "Valor inválido!"); return
        cur.execute("UPDATE compras SET valor=? WHERE id=?", (novo, compra_id)); conn.commit(); top.destroy(); carregar_compras(); carregar_contas()
    tk.Button(top, text="Salvar Preço Novo ✅", bg="green", fg="white", font=("Arial", 11, "bold"), command=salvar).pack(pady=10)
def carregar_compras():
    for w in frame_lista_compras.winfo_children(): w.destroy()
    ma = mes_ano_str(mes_atual[0], ano_atual[0])
    if mes_atual[0] == 12 and ano_atual[0] == 2026:
        rows = cur.execute("SELECT * FROM compras WHERE mes_ano=? OR mes_ano IS NULL OR mes_ano=''", (ma,)).fetchall()
    else:
        rows = cur.execute("SELECT * FROM compras WHERE mes_ano=?", (ma,)).fetchall()
    total_geral=0; total_comprado=0
    for row in rows:
        id_c=row[0]; item=row[1]; val=row[2]; comprado=row[4] if len(row)>4 else 0
        total_geral+=val
        if comprado: total_comprado+=val
        caixa = tk.Frame(frame_lista_compras, bg="#F5F5F5", relief="solid", bd=1, padx=8, pady=4); caixa.pack(fill="x", pady=3)
        topo = tk.Frame(caixa, bg="#F5F5F5"); topo.pack(fill="x")
        tk.Label(topo, text=f"{item} - R$ {val:.2f}", font=("Arial", 11, "bold"), bg="#F5F5F5").pack(side="left")
        tk.Button(topo, text="🗑️", command=lambda cid=id_c, it=item: excluir_compra(cid, it)).pack(side="right", padx=2)
        tk.Button(topo, text="✏️ Mudar Preço", command=lambda cid=id_c, it=item, v=val: editar_preco_compra(cid, it, v)).pack(side="right", padx=2)
        if comprado:
            tk.Button(caixa, text="✅ NO CESTINHO - Já descontado do salário", bg="green", fg="white", font=("Arial", 10, "bold"), command=lambda cid=id_c, c=comprado: alternar_comprado(cid, c)).pack(fill="x", pady=2)
        else:
            tk.Button(caixa, text="🛒 AINDA NÃO - Clique quando botar no cestinho", bg="orange", fg="white", font=("Arial", 10, "bold"), command=lambda cid=id_c, c=comprado: alternar_comprado(cid, c)).pack(fill="x", pady=2)
    lbl_total_compras.config(text=f"Total no Cestinho: R$ {total_geral:.2f}")
    lbl_total_compras_comprado.config(text=f"Já comprado e descontado do salário: R$ {total_comprado:.2f}")
def adicionar_compra():
    if not entry_item.get() or entry_item.get() == "Ex: Arroz, Feijão":
        messagebox.showwarning("Atenção", "Digite o que você botou no cestinho, ex: Arroz"); return
    if not entry_valor_compra.get().strip() or entry_valor_compra.get() == "Valor":
        messagebox.showwarning("Atenção", "Digite o valor que você achou no mercado!"); return
    try: valor = float(entry_valor_compra.get().replace(",", ".") or 0)
    except: messagebox.showwarning("Erro", "Valor inválido!"); return
    ma = mes_ano_str(mes_atual[0], ano_atual[0])
    cur.execute("INSERT INTO compras (item, valor, data_cadastro, comprado, mes_ano) VALUES (?,?,?,?,?)", (entry_item.get(), valor, datetime.now().strftime("%d/%m/%Y"), 1, ma))
    conn.commit(); entry_item.delete(0, tk.END); entry_valor_compra.delete(0, tk.END)
    carregar_compras(); carregar_contas()

tk.Label(aba_config, text="⚙️ Configurações", font=("Arial", 18, "bold"), bg="white").pack(pady=20)
frame_dev = tk.Frame(aba_config, bg="#E8F5E9", padx=20, pady=20, relief="solid", bd=1)
frame_dev.pack(fill="x", padx=20, pady=10)
tk.Label(frame_dev, text="Sobre Desenvolvedor:", font=("Arial", 14, "bold"), bg="#E8F5E9").pack(anchor="w")
tk.Label(frame_dev, text="Giovane Corange", font=("Arial", 16, "bold"), bg="#E8F5E9").pack(anchor="w", pady=(5,0))
tk.Label(frame_dev, text="WhatsApp / PIX: 51993359782", font=("Arial", 13), bg="#E8F5E9").pack(anchor="w", pady=5)
tk.Label(frame_dev, text="ADM Lar - Organize sua casa, sem complicação.", font=("Arial", 10, "italic"), fg="grey", bg="#E8F5E9").pack(anchor="w")
tk.Label(aba_config, text="Zona de Perigo:", font=("Arial", 12, "bold"), bg="white", fg="red").pack(pady=(20,5))
tk.Label(aba_config, text="Isso apaga TUDO: contas, compras e salários.\nNão tem como voltar.", font=("Arial", 10), bg="white", fg="grey", justify="center").pack(pady=2)
tk.Button(aba_config, text="🗑️ Zerar toda Memória do ADM_Lar", bg="red", fg="white", font=("Arial", 13, "bold"), padx=20, pady=10, command=zerar_todos_os_dados).pack(pady=15)

criar_botoes_mes()
lbl_ano.config(text=str(ano_atual[0]))
salario_dez = get_salario_mes(12, 2026)
if salario_dez:
    entry_salario.insert(0, str(salario_dez))
carregar_contas()
carregar_compras()
janela.mainloop()
