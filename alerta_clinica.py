import oracledb
import tkinter as tk
from tkinter import ttk
import winsound
from datetime import datetime
import getpass
import sys
import os
import ctypes

if getattr(sys, 'frozen', False):
    pasta_real = os.path.dirname(sys.executable)
else:
    pasta_real = os.path.dirname(os.path.abspath(__file__))

try:

    oracledb.init_oracle_client(lib_dir=pasta_real)
except Exception as e:
    pass


USER = 'seu_usuario_aqui'
PASS = 'sua_senha_aqui'
DSN = '192.168.0.X:1521/seu_banco'

SETOR_ALVO = 000 #ID DO SEU SETOR
NOME_SETOR = "NOME DO SETOR"

COR_FUNDO = "#fdfdfd"
COR_HEADER = "#e67e22" 
COR_TEXTO_ESCURO = "#2c3e50"
COR_TABELA_BG = "#ffffff"

ids_conhecidos = set() 
status_pacientes = {} 
primeira_leitura = True 
is_flashing = False


def tocar_som():
    winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)

def piscar_alerta(cor_atual):
    global is_flashing
    if not is_flashing:
        lbl_alerta.pack_forget()
        return
    
    nova_cor = "#c0392b" if cor_atual == COR_HEADER else COR_HEADER
    lbl_alerta.config(bg=nova_cor, fg="white")
    root.after(600, piscar_alerta, nova_cor) 

def reconhecer_paciente():
    global is_flashing
    is_flashing = False
    btn_ok.pack_forget()
    lbl_alerta.pack_forget()
    esconder_tela()
    
    
    for nr in status_pacientes:
        if status_pacientes[nr] == "AGUARDANDO":
            status_pacientes[nr] = "ATENDIDO"
            

    atualizar_tabela_visual()

def esconder_tela():
    root.iconify() 

def chamar_tela_para_frente():
    root.deiconify()
    root.state('normal')
    root.lift()
    root.attributes("-topmost", True)
    root.after(3000, lambda: root.attributes("-topmost", False))


linhas_banco = []

def atualizar_tabela_visual():
    """Função separada só para pintar a tabela com as cores e status certos"""
    for item in tree.get_children():
        tree.delete(item)
        
    for row in linhas_banco:
        hora, nome, nr_atend = row
        
        
        status_atual = status_pacientes.get(nr_atend, "ATENDIDO")
        
        
        tag_cor = "normal"
        if status_atual == "AGUARDANDO":
            tag_cor = "aguardando"
        elif status_atual == "ATENDIDO":
            tag_cor = "atendido"

        tree.insert("", tk.END, values=(hora, nr_atend, nome, status_atual), tags=(tag_cor,))

def atualizar_dados():
    global primeira_leitura, is_flashing, linhas_banco
    
    try:
        conn = oracledb.connect(user=USER, password=PASS, dsn=DSN)
        cursor = conn.cursor()

        
        query = f"""
        SELECT 
            TO_CHAR(a.dt_entrada, 'HH24:MI') as hora,
            (SELECT nm_pessoa_fisica FROM pessoa_fisica WHERE cd_pessoa_fisica = a.cd_pessoa_fisica) as paciente,
            a.nr_atendimento
        FROM atendimento_paciente a
        JOIN atend_paciente_unidade u ON a.nr_atendimento = u.nr_atendimento
        WHERE a.dt_entrada >= TRUNC(SYSDATE)
          AND a.cd_estabelecimento = 111
          AND u.cd_setor_atendimento = {SETOR_ALVO}
        ORDER BY a.dt_entrada DESC
        """
        cursor.execute(query)
        linhas_banco = cursor.fetchall()
        cursor.close()
        conn.close()

        novos_pacientes = []

        if linhas_banco:
            for row in linhas_banco:
                nr_atend = row[2]
                
                
                if nr_atend not in ids_conhecidos:
                    novos_pacientes.append(row)
                    ids_conhecidos.add(nr_atend)
                    
                    
                    if primeira_leitura:
                        status_pacientes[nr_atend] = "ATENDIDO"
                    else:
                        status_pacientes[nr_atend] = "AGUARDANDO"

            if primeira_leitura:
                novos_pacientes = []
                primeira_leitura = False

            if novos_pacientes:
                nome_novo = novos_pacientes[0][1] 
                is_flashing = True
                lbl_alerta.config(text=f"🚨 NOVO PACIENTE: {nome_novo.upper()} 🚨")
                lbl_alerta.pack(fill=tk.X, pady=10)
                btn_ok.pack(pady=10)
                
                chamar_tela_para_frente()
                tocar_som()
                piscar_alerta(COR_HEADER)

        
        atualizar_tabela_visual()
        lbl_status.config(text=f"🟢 Online | Atualizado às: {datetime.now().strftime('%H:%M:%S')}", fg="green")

    except Exception as e:

        erro_real = str(e).split('\n')[0]
        lbl_status.config(text=f"🔴 Erro: {erro_real}", fg="red")
        
    root.after(10000, atualizar_dados)


root = tk.Tk()
root.title(f"NOME DE SEU ESTABELECIMENTO - {NOME_SETOR}")
root.geometry("1000x600")
root.configure(bg=COR_FUNDO)
root.protocol("WM_DELETE_WINDOW", esconder_tela)

frame_topo = tk.Frame(root, bg=COR_HEADER, height=80)
frame_topo.pack(fill=tk.X)
frame_topo.pack_propagate(False) 

lbl_titulo = tk.Label(frame_topo, text=f"PAINEL DE ATENDIMENTO - {NOME_SETOR}", font=("Segoe UI", 24, "bold"), bg=COR_HEADER, fg="white")
lbl_titulo.pack(pady=15)

lbl_alerta = tk.Label(root, text="", font=("Segoe UI", 32, "bold"))

btn_ok = tk.Button(root, text="✔️ RECEBIDO / MARCAR COMO ATENDIDO", font=("Segoe UI", 16, "bold"), bg=COR_TEXTO_ESCURO, fg="white", cursor="hand2", padx=20, pady=5, command=reconhecer_paciente)

colunas = ("Hora", "Prontuário", "Paciente", "Status")
tree = ttk.Treeview(root, columns=colunas, show="headings", height=12)
tree.heading("Hora", text="HORA")
tree.heading("Prontuário", text="Nº ATENDIMENTO")
tree.heading("Paciente", text="NOME DO PACIENTE")
tree.heading("Status", text="STATUS")

tree.column("Hora", width=120, anchor=tk.CENTER)
tree.column("Prontuário", width=150, anchor=tk.CENTER)
tree.column("Paciente", width=500, anchor=tk.W)
tree.column("Status", width=200, anchor=tk.CENTER)

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview.Heading", font=("Segoe UI", 12, "bold"), background=COR_TEXTO_ESCURO, foreground="white", borderwidth=0)
style.configure("Treeview", font=("Segoe UI", 14), rowheight=40, background=COR_TABELA_BG, fieldbackground=COR_TABELA_BG)
style.map('Treeview', background=[('selected', COR_HEADER)])


tree.tag_configure("aguardando", foreground="#c0392b", font=("Segoe UI", 14, "bold"))
tree.tag_configure("atendido", foreground="#7f8c8d")
tree.tag_configure("normal", foreground="black")

tree.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)

lbl_status = tk.Label(root, text="Iniciando...", font=("Segoe UI", 11, "bold"), bg="#ecf0f1", bd=1, relief=tk.SUNKEN, anchor=tk.W, padx=10)
lbl_status.pack(side=tk.BOTTOM, fill=tk.X)

atualizar_dados()
root.mainloop()