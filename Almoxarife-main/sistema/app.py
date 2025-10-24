from flask import Flask, request, render_template, session, redirect, g
from db import get_db, query_db, execute_db
import bcrypt
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'chave_secreta_trocar'

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/')
def index():
    # Se já estiver logado, vai para a página principal
    if 'user_id' in session:
        return redirect('/principal')
    return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    # GET: mostrar formulário de login. ?force=1 limpa sessão e força exibição
    if request.method == 'GET':
        force = request.args.get('force')
        if force == '1':
            session.clear()
            return render_template('login.html')
        if 'user_id' in session:
            return redirect('/principal')
        return render_template('login.html')

    # POST: processa tentativa de autenticação
    email = request.form.get('email', '')
    senha = request.form.get('senha', '')

    # Busca o usuário
    user = query_db('SELECT * FROM usuario WHERE email = ?', (email,), one=True)
    if not user:
        return render_template('login.html', erro='Usuário não encontrado')

    # Senha padrão para o admin (apenas para facilitar testes locais)
    if email == 'admin@empresa.com' and senha == 'admin':
        session['user_id'] = user['id_usuario']
        session['user_name'] = user['nome']
        return redirect('/principal')

    try:
        senha_hash = user['senha_hash']
        if isinstance(senha_hash, str):
            senha_hash = senha_hash.encode('utf-8')

        if bcrypt.checkpw(senha.encode('utf-8'), senha_hash):
            session['user_id'] = user['id_usuario']
            session['user_name'] = user['nome']
            return redirect('/principal')
        else:
            return render_template('login.html', erro='Senha incorreta')
    except Exception as e:
        print(f"Erro na verificação da senha: {e}")
        return render_template('login.html', erro='Erro ao verificar senha')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/principal')
def principal():
    if 'user_id' not in session:
        return redirect('/')
    return render_template('principal.html', nome=session['user_name'])

@app.route('/produtos')
def produtos():
    if 'user_id' not in session:
        return redirect('/')
    rows = query_db('SELECT * FROM produto ORDER BY nome')
    produtos = []
    for row in rows:
        produto = dict(row)
        produtos.append(produto)
    return render_template('produtos.html', produtos=produtos)

@app.route('/adicionar_produto', methods=['POST'])
def adicionar_produto():
    # Coleta todos os campos do formulário
    codigo = request.form['codigo']
    nome = request.form['nome']
    categoria = request.form['categoria']
    material_cabeca = request.form.get('material_cabeca')
    material_cabo = request.form.get('material_cabo')
    tamanho = request.form.get('tamanho')
    peso = request.form.get('peso')
    estoque_minimo = request.form['estoque_minimo']
    estoque_atual = request.form['estoque_atual']
    observacoes = request.form.get('observacoes')

    # Validação básica
    if not all([codigo, nome, categoria, estoque_minimo, estoque_atual]):
        return "Campos obrigatórios não preenchidos", 400

    try:
        execute_db('''
            INSERT INTO produto (
                codigo, nome, categoria, material_cabeca, material_cabo,
                tamanho, peso, estoque_minimo, estoque_atual, observacoes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (codigo, nome, categoria, material_cabeca, material_cabo,
              tamanho, peso, estoque_minimo, estoque_atual, observacoes))
        return redirect('/produtos')
    except Exception as e:
        print(f"Erro ao adicionar produto: {e}")
        return "Erro ao adicionar produto", 500

@app.route('/editar_produto', methods=['POST'])
def editar_produto():
    id_produto = request.form['id_produto']
    codigo = request.form['codigo']
    nome = request.form['nome']
    categoria = request.form['categoria']
    material_cabeca = request.form.get('material_cabeca')
    material_cabo = request.form.get('material_cabo')
    tamanho = request.form.get('tamanho')
    peso = request.form.get('peso')
    estoque_minimo = request.form['estoque_minimo']
    estoque_atual = request.form['estoque_atual']
    observacoes = request.form.get('observacoes')

    if not all([id_produto, codigo, nome, categoria, estoque_minimo, estoque_atual]):
        return "Campos obrigatórios não preenchidos", 400

    try:
        execute_db('''
            UPDATE produto SET 
                codigo=?, nome=?, categoria=?, material_cabeca=?, material_cabo=?,
                tamanho=?, peso=?, estoque_minimo=?, estoque_atual=?, observacoes=?
            WHERE id_produto=?
        ''', (codigo, nome, categoria, material_cabeca, material_cabo,
              tamanho, peso, estoque_minimo, estoque_atual, observacoes, id_produto))
        return redirect('/produtos')
    except Exception as e:
        print(f"Erro ao editar produto: {e}")
        return "Erro ao editar produto", 500

@app.route('/excluir_produto/<int:id>')
def excluir_produto(id):
    if 'user_id' not in session:
        return redirect('/')
    try:
        execute_db('DELETE FROM produto WHERE id_produto = ?', (id,))
        return redirect('/produtos')
    except Exception as e:
        print(f"Erro ao excluir produto: {e}")
        return "Erro ao excluir produto", 500

@app.route('/estoque')
def estoque():
    if 'user_id' not in session:
        return redirect('/')
    produtos = query_db('SELECT * FROM produto ORDER BY nome')
    return render_template('estoque.html', produtos=produtos)

@app.route('/movimentar', methods=['POST'])
def movimentar():
    if 'user_id' not in session:
        return redirect('/')
        
    try:
        produto_id = request.form['produto_id']
        tipo = request.form['tipo']
        quantidade = int(request.form['quantidade'])
        data_movimentacao = request.form['data_movimentacao']
        observacoes = request.form.get('observacoes', '')
        user_id = session['user_id']

        # Validação básica
        if quantidade <= 0:
            return "Quantidade deve ser maior que zero", 400

        # Busca o produto
        produto = query_db('SELECT * FROM produto WHERE id_produto = ?', (produto_id,), one=True)
        if not produto:
            return "Produto não encontrado", 404

        # Verifica se há estoque suficiente para saída
        if tipo == 'SAIDA' and quantidade > produto['estoque_atual']:
            return "Estoque insuficiente para esta saída", 400

        # Calcula novo estoque
        novo_estoque = produto['estoque_atual'] + quantidade if tipo == 'ENTRADA' else produto['estoque_atual'] - quantidade

        # Atualiza o estoque
        execute_db('UPDATE produto SET estoque_atual = ? WHERE id_produto = ?', 
                  (novo_estoque, produto_id))

        # Registra a movimentação
        execute_db('''
            INSERT INTO movimentacao (
                produto_id, usuario_id, tipo, quantidade, 
                data_movimentacao, observacoes
            ) VALUES (?, ?, ?, ?, ?, ?)
        ''', (produto_id, user_id, tipo, quantidade, 
              data_movimentacao, observacoes))

        # Prepara alerta se necessário
        alerta = None
        if tipo == 'SAIDA' and novo_estoque < produto['estoque_minimo']:
            alerta = f"⚠ Atenção: Estoque do produto '{produto['nome']}' está abaixo do mínimo!"
        elif tipo == 'ENTRADA':
            alerta = f"✓ Entrada de {quantidade} unidades registrada com sucesso!"
        else:
            alerta = f"✓ Saída de {quantidade} unidades registrada com sucesso!"

        # Retorna a página com produtos atualizados em ordem alfabética
        produtos = query_db('SELECT * FROM produto ORDER BY nome')
        return render_template('estoque.html', produtos=produtos, alerta=alerta)

    except ValueError:
        return "Quantidade inválida", 400
    except Exception as e:
        print(f"Erro na movimentação: {e}")
        return "Erro ao processar movimentação", 500

if __name__ == '__main__':
    app.run(debug=True, port=8000)
