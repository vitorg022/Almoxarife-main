import sqlite3

# Caminho do banco de dados
db_path = "almoxarifado.db"

# Conectar ou criar o banco
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Criar tabelas manualmente (exemplo)
cursor.execute("""
CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    quantidade INTEGER NOT NULL,
    preco REAL NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS fornecedores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    telefone TEXT
)
""")

# Salvar alterações e fechar conexão
conn.commit()
conn.close()

print("Banco de dados e tabelas criados com sucesso!")
