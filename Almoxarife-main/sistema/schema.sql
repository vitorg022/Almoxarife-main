PRAGMA foreign_keys = ON;

CREATE TABLE usuario (
  id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
  nome TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  senha_hash TEXT NOT NULL,
  nivel_acesso TEXT DEFAULT 'operador'
);

CREATE TABLE produto (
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
);

CREATE TABLE movimentacao (
  id_mov INTEGER PRIMARY KEY AUTOINCREMENT,
  produto_id INTEGER NOT NULL,
  usuario_id INTEGER NOT NULL,
  tipo TEXT NOT NULL CHECK(tipo IN ('ENTRADA','SAIDA')),
  quantidade INTEGER NOT NULL CHECK(quantidade > 0),
  data_movimentacao TEXT NOT NULL,
  observacoes TEXT,
  FOREIGN KEY(produto_id) REFERENCES produto(id_produto) ON DELETE CASCADE,
  FOREIGN KEY(usuario_id) REFERENCES usuario(id_usuario) ON DELETE SET NULL
);

-- Usuário Admin (senha: admin)
INSERT INTO usuario (nome, email, senha_hash, nivel_acesso)
VALUES ('Admin', 'admin@empresa.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewIxzQQKp3.8nP5q', 'admin');

-- Produtos exemplo
INSERT INTO produto (codigo, nome, categoria, material_cabeca, material_cabo, tamanho, peso, estoque_minimo, estoque_atual, observacoes)
VALUES
('MTH-001','Martelo Standard','Martelo','Aço','Madeira','Médio','0.75',5,10,'Cabeça lisa'),
('MTH-002','Martelo de Borracha','Martelo','Borracha','Fibra','Médio','0.60',3,5,'Usado para acabamentos'),
('CHV-001','Chave de Fenda 3mm','Chave de Fenda','Aço','Plástico isolante','3mm','0.05',10,50,'Ponta imantada');
