import sqlite3

# Conectar ao banco
conn = sqlite3.connect("almoxarifado.db")
c = conn.cursor()

# Listar usuários
print("=== Usuários ===")
for row in c.execute("SELECT id_usuario, nome, email, nivel_acesso FROM usuario"):
    print(row)

# Listar produtos
print("\n=== Produtos ===")
for row in c.execute("SELECT id_produto, nome, estoque_atual, estoque_minimo FROM produto"):
    print(row)

# Listar movimentações
print("\n=== Movimentações ===")
for row in c.execute("SELECT id_mov, produto_id, usuario_id, tipo, quantidade, data_movimentacao FROM movimentacao"):
    print(row)

conn.close()

#Teste de verificação do banco de dados ok, 23/10