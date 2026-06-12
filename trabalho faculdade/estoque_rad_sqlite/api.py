import sqlite3
from flask import Flask, request, jsonify
import os

# Arquivo do banco (no mesmo diretório)
DB_PATH = os.path.join(os.path.dirname(__file__), 'estoque.db')

# Cria a tabela se não existir (faz logo na inicialização)
def cria_tabela_simples():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            categoria TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            preco REAL NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

cria_tabela_simples()

app = Flask(__name__)


# Rota raiz só para testar
@app.route('/')
def raiz():
    return jsonify({'status': 'ok', 'message': 'API simples de estoque'})


# Listar todos os produtos
@app.route('/produtos', methods=['GET'])
def listar_produtos():
    # abre e fecha conexão dentro da rota (jeito simples)
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute('SELECT * FROM produtos')
        rows = c.fetchall()
        conn.close()
        # converte para lista de dicts
        items = [dict(r) for r in rows]
        return jsonify(items)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Buscar por ID
@app.route('/produtos/<int:produto_id>', methods=['GET'])
def buscar_produto(produto_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute('SELECT * FROM produtos WHERE id = ?', (produto_id,))
        row = c.fetchone()
        conn.close()
        if row is None:
            return jsonify({'error': 'Produto não encontrado'}), 404
        return jsonify(dict(row))
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Cadastrar novo produto (recebe JSON)
@app.route('/produtos', methods=['POST'])
def cadastrar_produto():
    try:
        data = request.get_json() or {}
        nome = data.get('nome')
        categoria = data.get('categoria')
        quantidade = data.get('quantidade')
        preco = data.get('preco')
        if not nome or not categoria or quantidade is None or preco is None:
            return jsonify({'error': 'Dados incompletos'}), 400
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('INSERT INTO produtos (nome, categoria, quantidade, preco) VALUES (?,?,?,?)',
                  (nome, categoria, int(quantidade), float(preco)))
        conn.commit()
        new_id = c.lastrowid
        conn.close()
        return jsonify({'id': new_id, 'nome': nome, 'categoria': categoria, 'quantidade': int(quantidade), 'preco': float(preco)}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Atualizar produto por ID
@app.route('/produtos/<int:produto_id>', methods=['PUT'])
def atualizar_produto(produto_id):
    try:
        data = request.get_json() or {}
        nome = data.get('nome')
        categoria = data.get('categoria')
        quantidade = data.get('quantidade')
        preco = data.get('preco')
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute('SELECT * FROM produtos WHERE id = ?', (produto_id,))
        row = c.fetchone()
        if row is None:
            conn.close()
            return jsonify({'error': 'Produto não encontrado'}), 404
        # usa os valores novos se fornecidos, senão mantém os antigos
        nome_n = nome or row['nome']
        categoria_n = categoria or row['categoria']
        quantidade_n = int(quantidade) if quantidade is not None else row['quantidade']
        preco_n = float(preco) if preco is not None else row['preco']
        c.execute('UPDATE produtos SET nome=?, categoria=?, quantidade=?, preco=? WHERE id=?',
                  (nome_n, categoria_n, quantidade_n, preco_n, produto_id))
        conn.commit()
        c.execute('SELECT * FROM produtos WHERE id = ?', (produto_id,))
        updated = c.fetchone()
        conn.close()
        return jsonify(dict(updated))
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Excluir produto por ID
@app.route('/produtos/<int:produto_id>', methods=['DELETE'])
def excluir_produto(produto_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT id FROM produtos WHERE id = ?', (produto_id,))
        row = c.fetchone()
        if row is None:
            conn.close()
            return jsonify({'error': 'Produto não encontrado'}), 404
        c.execute('DELETE FROM produtos WHERE id = ?', (produto_id,))
        conn.commit()
        conn.close()
        return jsonify({'message': 'Produto excluído com sucesso'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
