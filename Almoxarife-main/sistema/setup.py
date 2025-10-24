import sqlite3
import bcrypt

conn = sqlite3.connect("almoxarifado.db")
c = conn.cursor()

# Criar tabelas
c.execute('''
CREATE TABLE IF NOT EXISTS usuario (
  id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
  nome TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  senha_hash BLOB NOT NULL,
  nivel_acesso TEXT DEFAULT 'operador'
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS produto (
  id_produto INTEGER PRIMARY KEY AUTOINCREMENT,
  codigo TEXT,
  nome TEXT NOT NULL,
  categoria TEXT,
  material_cabeca TEXT,
  material_cabo TEXT,
  tamanho TEXT,
  peso REAL,
  estoque_minimo INTEGER DEFAULT 0,
  estoque_atual INTEGER DEFAULT 0,
  observacoes TEXT
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS movimentacao (
  id_mov INTEGER PRIMARY KEY AUTOINCREMENT,
  produto_id INTEGER NOT NULL,
  usuario_id INTEGER NOT NULL,
  tipo TEXT NOT NULL CHECK(tipo IN ('ENTRADA','SAIDA')),
  quantidade INTEGER NOT NULL CHECK(quantidade > 0),
  data_movimentacao TEXT NOT NULL,
  observacoes TEXT,
  FOREIGN KEY(produto_id) REFERENCES produto(id_produto) ON DELETE CASCADE,
  FOREIGN KEY(usuario_id) REFERENCES usuario(id_usuario) ON DELETE SET NULL
)
''')

# Criar admin
senha = "admin123"
senha_hash = bcrypt.hashpw(senha.encode(), bcrypt.gensalt())
c.execute("INSERT INTO usuario (nome, email, senha_hash, nivel_acesso) VALUES (?, ?, ?, ?)",
          ("Admin", "admin@empresa.com", senha_hash, "admin"))

# Produtos exemplo
produtos = [
    ('MTH-001','Martelo Standard','Martelo','Aço','Madeira','Médio',0.75,5,10,'Cabeça lisa'),
    ('MTH-002','Martelo de Borracha','Martelo','Borracha','Fibra','Médio',0.60,3,5,'Usado para acabamentos'),
    ('CHV-001','Chave de Fenda 3mm','Chave de Fenda','Aço','Plástico isolante','3mm',0.05,10,50,'Ponta imantada')
]

for p in produtos:
    c.execute('''INSERT INTO produto (codigo, nome, categoria, material_cabeca, material_cabo, tamanho, peso, estoque_minimo, estoque_atual, observacoes)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', p)

conn.commit()
conn.close()

print("Banco e usuário admin criados com sucesso!")
print("Login: admin@empresa.com | Senha: admin123")
