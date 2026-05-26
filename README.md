# 💰 SaiDaDívida

> Planejador financeiro pessoal anônimo — projeto acadêmico do curso de Inteligência Artificial, módulo de Banco de Dados.

Aplicação web em **Python (Flask) + MySQL** que ajuda usuários a montarem um plano realista para quitar dívidas. Não coleta dados sensíveis (CPF, conta bancária, senhas).

---

## 🎯 O que o app faz

1. Usuário responde um formulário sobre renda, gastos e dívidas
2. O sistema separa gastos em **essenciais** (alimentação, aluguel, água, luz, transporte) e **não-essenciais** (lazer, streaming, compras)
3. Calcula em quantos meses ele consegue quitar a dívida cortando os não-essenciais
4. Simula cenário alternativo se o usuário topa fazer renda extra
5. Gera recomendações personalizadas
6. Tudo é gravado no banco (sem identificar a pessoa)

---

## 🧱 Estrutura do projeto

```
saidadivida/
├── app.py                  # Servidor Flask principal
├── config.py               # Credenciais do MySQL
├── requirements.txt        # Dependências Python
├── database/
│   ├── schema.sql          # Script de criação do BD
│   └── conexao.py          # Funções de conexão com MySQL
├── services/
│   └── calculadora.py      # Lógica de cálculo do plano
├── templates/              # HTMLs (Jinja2 + Bootstrap)
│   ├── base.html
│   ├── index.html
│   ├── formulario.html
│   ├── resultado.html
│   └── historico.html
└── static/
    └── css/style.css       # Estilo customizado
```

---

## 🗄️ Banco de Dados (MySQL)

5 tabelas relacionadas:

| Tabela | Função |
|--------|--------|
| `usuarios` | Identificador anônimo (sem dados pessoais) |
| `perfil_financeiro` | Renda, dia de pagamento, disponibilidade pra renda extra |
| `gastos` | Cada gasto declarado, classificado em essencial/não-essencial |
| `dividas` | Cada dívida do usuário |
| `planos_gerados` | Resultado do cálculo gerado pelo sistema |

Relacionamentos via **chaves estrangeiras com `ON DELETE CASCADE`** e uma `VIEW` (`vw_resumo_perfil`) que faz JOIN automático.

---

## 🚀 Como rodar

### 1. Pré-requisitos

- Python 3.10 ou superior
- MySQL 8.0 (ou MariaDB)
- pip

### 2. Criar o banco de dados

Abra o MySQL Workbench ou o terminal do MySQL e rode:

```bash
mysql -u root -p < database/schema.sql
```

Isso cria o banco `saidadivida` com todas as tabelas e dados de exemplo.

### 3. Configurar credenciais

Edite o arquivo `config.py` e troque a senha pelo password do seu MySQL:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'SUA_SENHA_AQUI',   # <-- aqui
    'database': 'saidadivida',
    'port': 3306,
    'charset': 'utf8mb4'
}
```

### 4. Instalar dependências

```bash
pip install -r requirements.txt
```

### 5. Rodar o servidor

```bash
python app.py
```

Acesse: **http://localhost:5000**

---

## 🧪 Como apresentar pro professor

**Roteiro sugerido (5-7 min):**

1. **Mostrar o BD** — abrir o MySQL Workbench e mostrar as 5 tabelas, as foreign keys e a VIEW. Rodar um `SELECT * FROM vw_resumo_perfil;`
2. **Mostrar o app rodando** — preencher o formulário com um caso real (ex: renda R$ 2500, dívida R$ 3000, gastos misturados)
3. **Mostrar o resultado** — explicar como o cálculo foi feito (não é só CRUD, tem lógica de negócio)
4. **Rodar o histórico** — provar que os dados ficaram no banco
5. **Mostrar uma query no MySQL** — algo como `SELECT * FROM gastos WHERE id_perfil = 1 ORDER BY valor DESC;` pra mostrar que é dado real

---

## 🌟 Diferenciais do projeto

- ✅ **5 tabelas relacionadas** com FK e CASCADE
- ✅ **VIEW** com JOIN entre 3 tabelas
- ✅ **ENUM, DECIMAL, BOOLEAN, CHECK constraint** (variedade de tipos)
- ✅ **Lógica de negócio real** (não é CRUD genérico)
- ✅ **Sem dados sensíveis** (privacidade by design)
- ✅ **Interface profissional** com Bootstrap

---

## 🔮 Evolução futura (fase 2)

Após quitar a dívida, ajudar o usuário a **poupar/investir** o valor que ele estava usando pra pagar:

- Nova tabela `metas_poupanca`
- Cálculo de quanto tempo pra atingir uma meta (ex: viagem, reserva de emergência)
- Sugestões de aplicações conservadoras (Tesouro Direto, CDB)

---

## 👥 Autores

Projeto desenvolvido para o curso de Inteligência Artificial - Módulo de Banco de Dados.
