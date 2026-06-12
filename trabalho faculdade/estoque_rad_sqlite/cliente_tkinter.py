import requests
import tkinter as tk
from tkinter import ttk, messagebox

# Endereço da API
API_URL = 'http://127.0.0.1:5000'

# Programa simples, sem classes. Tudo em funções e variáveis globais.

# --- Funções que falam com a API ---
def listar():
    """Faz GET /produtos e mostra na tabela"""
    try:
        r = requests.get(f"{API_URL}/produtos", timeout=5)
        r.raise_for_status()
        items = r.json()
    except Exception as e:
        messagebox.showerror('Erro', f'Não foi possível listar: {e}')
        return
    # limpa tabela
    for row in tree.get_children():
        tree.delete(row)
    # insere linhas
    for p in items:
        tree.insert('', 'end', values=(p.get('id'), p.get('nome'), p.get('categoria'), p.get('quantidade'), p.get('preco')))


def buscar_id():
    """Busca produto por ID e preenche os campos"""
    pid = entry_vars['id'].get().strip()
    if not pid:
        messagebox.showwarning('Atenção', 'Digite o ID para buscar')
        return
    try:
        r = requests.get(f"{API_URL}/produtos/{pid}", timeout=5)
        if r.status_code == 404:
            messagebox.showinfo('Info', 'Produto não encontrado')
            return
        r.raise_for_status()
        p = r.json()
    except Exception as e:
        messagebox.showerror('Erro', f'Erro ao buscar: {e}')
        return
    # preenche campos
    entry_vars['id'].set(p.get('id'))
    entry_vars['nome'].set(p.get('nome'))
    entry_vars['categoria'].set(p.get('categoria'))
    entry_vars['quantidade'].set(p.get('quantidade'))
    entry_vars['preco'].set(p.get('preco'))


def cadastrar():
    """Lê campos e envia POST /produtos"""
    nome = entry_vars['nome'].get().strip()
    categoria = entry_vars['categoria'].get().strip()
    quantidade = entry_vars['quantidade'].get().strip()
    preco = entry_vars['preco'].get().strip()
    if not nome or not categoria or not quantidade or not preco:
        messagebox.showwarning('Atenção', 'Preencha todos os campos')
        return
    try:
        payload = {'nome': nome, 'categoria': categoria, 'quantidade': int(quantidade), 'preco': float(preco)}
    except Exception:
        messagebox.showwarning('Erro', 'Quantidade deve ser inteiro e preço número')
        return
    try:
        r = requests.post(f"{API_URL}/produtos", json=payload, timeout=5)
        r.raise_for_status()
        messagebox.showinfo('Sucesso', 'Produto cadastrado')
        listar()
        limpar()
    except Exception as e:
        messagebox.showerror('Erro', f'Erro ao cadastrar: {e}')


def atualizar():
    """Atualiza produto pelo ID (envia PUT)"""
    pid = entry_vars['id'].get().strip()
    if not pid:
        messagebox.showwarning('Atenção', 'Informe o ID para atualizar')
        return
    try:
        payload = {
            'nome': entry_vars['nome'].get().strip(),
            'categoria': entry_vars['categoria'].get().strip(),
            'quantidade': int(entry_vars['quantidade'].get().strip()),
            'preco': float(entry_vars['preco'].get().strip()),
        }
    except Exception:
        messagebox.showwarning('Erro', 'Quantidade deve ser inteiro e preço número')
        return
    try:
        r = requests.put(f"{API_URL}/produtos/{pid}", json=payload, timeout=5)
        if r.status_code == 404:
            messagebox.showinfo('Info', 'Produto não encontrado')
            return
        r.raise_for_status()
        messagebox.showinfo('Sucesso', 'Produto atualizado')
        listar()
    except Exception as e:
        messagebox.showerror('Erro', f'Erro ao atualizar: {e}')


def excluir():
    """Exclui produto pelo ID (DELETE)"""
    pid = entry_vars['id'].get().strip()
    if not pid:
        messagebox.showwarning('Atenção', 'Informe o ID para excluir')
        return
    if not messagebox.askyesno('Confirmar', 'Deseja excluir?'):
        return
    try:
        r = requests.delete(f"{API_URL}/produtos/{pid}", timeout=5)
        if r.status_code == 404:
            messagebox.showinfo('Info', 'Produto não encontrado')
            return
        r.raise_for_status()
        messagebox.showinfo('Sucesso', 'Produto excluído')
        listar()
        limpar()
    except Exception as e:
        messagebox.showerror('Erro', f'Erro ao excluir: {e}')


def limpar():
    """Limpa todos os campos de entrada"""
    for k in entry_vars:
        entry_vars[k].set('')


def on_tree_select(event):
    """Quando clica na tabela, preenche os campos"""
    sel = tree.selection()
    if not sel:
        return
    vals = tree.item(sel[0], 'values')
    # vals = (id, nome, categoria, quantidade, preco)
    entry_vars['id'].set(vals[0])
    entry_vars['nome'].set(vals[1])
    entry_vars['categoria'].set(vals[2])
    entry_vars['quantidade'].set(vals[3])
    entry_vars['preco'].set(vals[4])


# --- Montagem da interface (parte principal) ---
root = tk.Tk()
root.title('Controle de Estoque - Simples')

# Variáveis simples para os campos
entry_vars = {
    'id': tk.StringVar(),
    'nome': tk.StringVar(),
    'categoria': tk.StringVar(),
    'quantidade': tk.StringVar(),
    'preco': tk.StringVar(),
}

# Labels e entradas
labels = ['ID', 'Nome', 'Categoria', 'Quantidade', 'Preço']
keys = ['id', 'nome', 'categoria', 'quantidade', 'preco']
for i, (lab, key) in enumerate(zip(labels, keys)):
    tk.Label(root, text=lab).grid(row=i, column=0, padx=5, pady=3, sticky='w')
    tk.Entry(root, textvariable=entry_vars[key]).grid(row=i, column=1, padx=5, pady=3, sticky='we')

# Botões
btns = [
    ('Listar', listar),
    ('Buscar ID', buscar_id),
    ('Cadastrar', cadastrar),
    ('Atualizar', atualizar),
    ('Excluir', excluir),
    ('Limpar', limpar),
]
for j, (text, cmd) in enumerate(btns):
    tk.Button(root, text=text, command=cmd).grid(row=0, column=2+j, padx=4, pady=3)

# Tabela (Treeview) para mostrar produtos
cols = ('id', 'nome', 'categoria', 'quantidade', 'preco')
tree = ttk.Treeview(root, columns=cols, show='headings')
for c in cols:
    tree.heading(c, text=c.upper())
    tree.column(c, width=100)
tree.grid(row=6, column=0, columnspan=6, padx=5, pady=8, sticky='nsew')
tree.bind('<<TreeviewSelect>>', on_tree_select)

# Permite redimensionar coluna/linha da janela
root.columnconfigure(1, weight=1)
root.rowconfigure(6, weight=1)

# Inicia mostrando a lista
listar()

root.geometry('900x400')
root.mainloop()
