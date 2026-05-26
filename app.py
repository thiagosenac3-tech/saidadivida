"""
SaiDaDívida - Planejador Financeiro Pessoal
Aplicação web em Flask + MySQL
"""
from flask import Flask, render_template, request, redirect, url_for, session, flash
from config import SECRET_KEY, DEBUG
from database.conexao import executar_query
from services.calculadora import calcular_plano

app = Flask(__name__)
app.secret_key = SECRET_KEY


# =========================================================
# ROTA: Página inicial
# =========================================================
@app.route('/')
def index():
    return render_template('index.html')


# =========================================================
# ROTA: Formulário de cadastro do perfil
# =========================================================
@app.route('/formulario', methods=['GET', 'POST'])
def formulario():
    if request.method == 'POST':
        try:
            # 1. Criar usuário anônimo
            apelido = request.form.get('apelido') or 'Anônimo'
            id_usuario = executar_query(
                "INSERT INTO usuarios (apelido) VALUES (%s)",
                (apelido,)
            )

            # 2. Criar perfil financeiro
            renda = float(request.form['renda_mensal'])
            dia_recebimento = int(request.form['dia_recebimento'])
            tem_renda_extra = request.form.get('tem_renda_extra') == 'on'
            valor_renda_extra = float(request.form.get('valor_renda_extra') or 0)
            disponibilidade = request.form.get('disponibilidade_extra', 'nao')

            id_perfil = executar_query(
                """INSERT INTO perfil_financeiro 
                   (id_usuario, renda_mensal, dia_recebimento, tem_renda_extra, 
                    valor_renda_extra, disponibilidade_extra)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (id_usuario, renda, dia_recebimento, tem_renda_extra,
                 valor_renda_extra, disponibilidade)
            )

            # 3. Inserir gastos essenciais
            categorias_essenciais = {
                'aluguel': 'Aluguel/Financiamento',
                'alimentacao': 'Alimentação',
                'energia': 'Energia elétrica',
                'agua': 'Água',
                'transporte': 'Transporte',
                'saude': 'Saúde/Plano de saúde'
            }
            for campo, nome in categorias_essenciais.items():
                valor = float(request.form.get(f'gasto_{campo}') or 0)
                if valor > 0:
                    executar_query(
                        "INSERT INTO gastos (id_perfil, categoria, valor, tipo) VALUES (%s, %s, %s, 'essencial')",
                        (id_perfil, nome, valor)
                    )

            # 4. Inserir gastos não-essenciais
            categorias_nao_essenciais = {
                'streaming': 'Streaming/Assinaturas',
                'lazer': 'Lazer/Restaurantes',
                'compras': 'Compras supérfluas',
                'outros_nao': 'Outros não-essenciais'
            }
            for campo, nome in categorias_nao_essenciais.items():
                valor = float(request.form.get(f'gasto_{campo}') or 0)
                if valor > 0:
                    executar_query(
                        "INSERT INTO gastos (id_perfil, categoria, valor, tipo) VALUES (%s, %s, %s, 'nao_essencial')",
                        (id_perfil, nome, valor)
                    )

            # 5. Inserir dívida
            descricao_divida = request.form.get('descricao_divida') or 'Dívida geral'
            valor_divida = float(request.form.get('valor_divida') or 0)
            juros = float(request.form.get('juros_mensal') or 0)

            if valor_divida > 0:
                executar_query(
                    """INSERT INTO dividas (id_perfil, descricao, valor_total, juros_mensal)
                       VALUES (%s, %s, %s, %s)""",
                    (id_perfil, descricao_divida, valor_divida, juros)
                )

            # 6. Salvar id_perfil na sessão e redirecionar
            session['id_perfil'] = id_perfil
            return redirect(url_for('resultado'))

        except Exception as e:
            flash(f'Erro ao processar formulário: {e}', 'danger')
            return redirect(url_for('formulario'))

    return render_template('formulario.html')


# =========================================================
# ROTA: Resultado do plano
# =========================================================
@app.route('/resultado')
def resultado():
    id_perfil = session.get('id_perfil')
    if not id_perfil:
        flash('Nenhum perfil encontrado. Preencha o formulário primeiro.', 'warning')
        return redirect(url_for('formulario'))

    plano = calcular_plano(id_perfil)
    if not plano:
        flash('Erro ao gerar o plano.', 'danger')
        return redirect(url_for('formulario'))

    return render_template('resultado.html', plano=plano)


# =========================================================
# ROTA: Histórico (mostra todos os planos do banco - útil pra demonstração)
# =========================================================
@app.route('/historico')
def historico():
    planos = executar_query(
        """SELECT p.*, u.apelido, pf.renda_mensal
           FROM planos_gerados p
           JOIN perfil_financeiro pf ON p.id_perfil = pf.id_perfil
           JOIN usuarios u ON pf.id_usuario = u.id_usuario
           ORDER BY p.data_geracao DESC
           LIMIT 20""",
        fetch=True
    )
    return render_template('historico.html', planos=planos or [])


# =========================================================
# Inicialização
# =========================================================
if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=DEBUG, host='0.0.0.0', port=port)
