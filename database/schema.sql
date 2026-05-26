-- =====================================================
-- SaiDaDívida - Script de Criação do Banco de Dados
-- =====================================================
-- Projeto: Planejador Financeiro Pessoal
-- Curso de Inteligência Artificial - Módulo de Banco de Dados
-- =====================================================

DROP DATABASE IF EXISTS saidadivida;
CREATE DATABASE saidadivida CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE saidadivida;

-- =====================================================
-- TABELA: usuarios
-- Armazena apenas um identificador anônimo (sem dados pessoais)
-- =====================================================
CREATE TABLE usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    apelido VARCHAR(50) DEFAULT 'Anônimo',
    data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- =====================================================
-- TABELA: perfil_financeiro
-- Cada sessão de planejamento gera um perfil
-- =====================================================
CREATE TABLE perfil_financeiro (
    id_perfil INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    renda_mensal DECIMAL(10,2) NOT NULL,
    dia_recebimento INT NOT NULL CHECK (dia_recebimento BETWEEN 1 AND 31),
    tem_renda_extra BOOLEAN DEFAULT FALSE,
    valor_renda_extra DECIMAL(10,2) DEFAULT 0.00,
    disponibilidade_extra ENUM('sim', 'nao', 'talvez') DEFAULT 'nao',
    data_preenchimento DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
) ENGINE=InnoDB;

-- =====================================================
-- TABELA: gastos
-- Armazena cada gasto declarado pelo usuário
-- =====================================================
CREATE TABLE gastos (
    id_gasto INT AUTO_INCREMENT PRIMARY KEY,
    id_perfil INT NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    valor DECIMAL(10,2) NOT NULL,
    tipo ENUM('essencial', 'nao_essencial') NOT NULL,
    FOREIGN KEY (id_perfil) REFERENCES perfil_financeiro(id_perfil) ON DELETE CASCADE
) ENGINE=InnoDB;

-- =====================================================
-- TABELA: dividas
-- Armazena cada dívida do usuário
-- =====================================================
CREATE TABLE dividas (
    id_divida INT AUTO_INCREMENT PRIMARY KEY,
    id_perfil INT NOT NULL,
    descricao VARCHAR(100) NOT NULL,
    valor_total DECIMAL(10,2) NOT NULL,
    juros_mensal DECIMAL(5,2) DEFAULT 0.00,
    parcelas_restantes INT DEFAULT 0,
    FOREIGN KEY (id_perfil) REFERENCES perfil_financeiro(id_perfil) ON DELETE CASCADE
) ENGINE=InnoDB;

-- =====================================================
-- TABELA: planos_gerados
-- Armazena o resultado calculado pelo sistema
-- =====================================================
CREATE TABLE planos_gerados (
    id_plano INT AUTO_INCREMENT PRIMARY KEY,
    id_perfil INT NOT NULL,
    valor_economia_mensal DECIMAL(10,2) NOT NULL,
    meses_para_quitar INT NOT NULL,
    meses_com_renda_extra INT DEFAULT NULL,
    data_geracao DATETIME DEFAULT CURRENT_TIMESTAMP,
    recomendacoes TEXT,
    FOREIGN KEY (id_perfil) REFERENCES perfil_financeiro(id_perfil) ON DELETE CASCADE
) ENGINE=InnoDB;

-- =====================================================
-- DADOS DE EXEMPLO (SEEDS) PARA TESTAR
-- =====================================================

-- Usuário de exemplo
INSERT INTO usuarios (apelido) VALUES ('Usuario Teste');

-- Perfil financeiro
INSERT INTO perfil_financeiro 
    (id_usuario, renda_mensal, dia_recebimento, tem_renda_extra, valor_renda_extra, disponibilidade_extra)
VALUES 
    (1, 2500.00, 5, FALSE, 0.00, 'sim');

-- Gastos essenciais
INSERT INTO gastos (id_perfil, categoria, valor, tipo) VALUES
    (1, 'Aluguel', 800.00, 'essencial'),
    (1, 'Alimentação', 500.00, 'essencial'),
    (1, 'Energia elétrica', 120.00, 'essencial'),
    (1, 'Água', 60.00, 'essencial'),
    (1, 'Transporte', 200.00, 'essencial');

-- Gastos não-essenciais
INSERT INTO gastos (id_perfil, categoria, valor, tipo) VALUES
    (1, 'Streaming (Netflix, Spotify)', 80.00, 'nao_essencial'),
    (1, 'Lazer/Restaurantes', 250.00, 'nao_essencial'),
    (1, 'Compras supérfluas', 150.00, 'nao_essencial');

-- Dívida de exemplo
INSERT INTO dividas (id_perfil, descricao, valor_total, juros_mensal, parcelas_restantes) VALUES
    (1, 'Cartão de crédito', 3000.00, 12.00, 0);

-- =====================================================
-- VIEWS ÚTEIS PARA CONSULTAS
-- =====================================================

CREATE VIEW vw_resumo_perfil AS
SELECT 
    p.id_perfil,
    u.apelido,
    p.renda_mensal,
    (SELECT COALESCE(SUM(valor),0) FROM gastos WHERE id_perfil = p.id_perfil AND tipo = 'essencial') AS total_essencial,
    (SELECT COALESCE(SUM(valor),0) FROM gastos WHERE id_perfil = p.id_perfil AND tipo = 'nao_essencial') AS total_nao_essencial,
    (SELECT COALESCE(SUM(valor_total),0) FROM dividas WHERE id_perfil = p.id_perfil) AS total_dividas
FROM perfil_financeiro p
JOIN usuarios u ON p.id_usuario = u.id_usuario;

-- =====================================================
-- FIM DO SCRIPT
-- =====================================================
