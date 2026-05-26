"""
Calculadora Financeira - Cérebro do app
Calcula o plano de quitação de dívidas com base no perfil do usuário.
"""
import math
from database.conexao import executar_query


def calcular_plano(id_perfil):
    """
    Gera o plano financeiro para um perfil específico.
    Retorna um dicionário com todos os números e recomendações.
    """

    # 1. Buscar dados do perfil
    perfil = executar_query(
        "SELECT * FROM perfil_financeiro WHERE id_perfil = %s",
        (id_perfil,),
        fetch=True
    )
    if not perfil:
        return None
    perfil = perfil[0]

    # 2. Buscar gastos agrupados por tipo
    gastos_essenciais = executar_query(
        "SELECT COALESCE(SUM(valor),0) AS total FROM gastos WHERE id_perfil = %s AND tipo = 'essencial'",
        (id_perfil,), fetch=True
    )[0]['total']

    gastos_nao_essenciais = executar_query(
        "SELECT COALESCE(SUM(valor),0) AS total FROM gastos WHERE id_perfil = %s AND tipo = 'nao_essencial'",
        (id_perfil,), fetch=True
    )[0]['total']

    # 3. Buscar total de dívidas
    total_dividas = executar_query(
        "SELECT COALESCE(SUM(valor_total),0) AS total FROM dividas WHERE id_perfil = %s",
        (id_perfil,), fetch=True
    )[0]['total']

    # Converter para float (vem como Decimal do MySQL)
    renda = float(perfil['renda_mensal'])
    gastos_essenciais = float(gastos_essenciais)
    gastos_nao_essenciais = float(gastos_nao_essenciais)
    total_dividas = float(total_dividas)
    renda_extra = float(perfil['valor_renda_extra'] or 0)

    # 4. Cálculos principais
    saldo_atual = renda - gastos_essenciais - gastos_nao_essenciais
    sobra_otimizada = renda - gastos_essenciais  # cortando gastos não-essenciais

    # Meses para quitar (cenário otimizado)
    if sobra_otimizada > 0 and total_dividas > 0:
        meses_para_quitar = math.ceil(total_dividas / sobra_otimizada)
    else:
        meses_para_quitar = -1  # indica que é inviável

    # Cenário com renda extra
    meses_com_renda_extra = None
    if perfil['disponibilidade_extra'] in ('sim', 'talvez') and total_dividas > 0:
        sobra_com_extra = sobra_otimizada + renda_extra
        if sobra_com_extra > 0:
            meses_com_renda_extra = math.ceil(total_dividas / sobra_com_extra)

    # 5. Gerar recomendações
    recomendacoes = []

    if gastos_nao_essenciais > renda * 0.20:
        recomendacoes.append(
            f"⚠️ Seus gastos não-essenciais (R${gastos_nao_essenciais:.2f}) "
            f"representam mais de 20% da sua renda. Cortá-los acelera muito a quitação."
        )

    if total_dividas > renda * 0.50:
        recomendacoes.append(
            "⚠️ Sua dívida supera 50% da renda mensal. "
            "Considere negociar com o credor para reduzir juros ou parcelar."
        )

    if saldo_atual < 0:
        recomendacoes.append(
            f"🚨 Atenção: seus gastos atuais (R${gastos_essenciais + gastos_nao_essenciais:.2f}) "
            f"já superam sua renda. Cortar não-essenciais é URGENTE."
        )

    if perfil['disponibilidade_extra'] == 'sim' and meses_com_renda_extra:
        diferenca = meses_para_quitar - meses_com_renda_extra if meses_para_quitar > 0 else 0
        if diferenca > 0:
            recomendacoes.append(
                f"💡 Com renda extra de R${renda_extra:.2f}/mês você quita "
                f"{diferenca} mês(es) mais rápido!"
            )

    if meses_para_quitar > 0 and meses_para_quitar <= 6:
        recomendacoes.append(
            "✅ Bom cenário! Em menos de 6 meses você se livra das dívidas."
        )

    if not recomendacoes:
        recomendacoes.append("✅ Sua situação financeira está sob controle. Continue assim!")

    texto_recomendacoes = "\n".join(recomendacoes)

    # 6. Salvar o plano gerado no banco
    id_plano = executar_query(
        """INSERT INTO planos_gerados 
           (id_perfil, valor_economia_mensal, meses_para_quitar, meses_com_renda_extra, recomendacoes)
           VALUES (%s, %s, %s, %s, %s)""",
        (id_perfil, sobra_otimizada, max(meses_para_quitar, 0), meses_com_renda_extra, texto_recomendacoes)
    )

    # 7. Retornar resultado completo
    return {
        'id_plano': id_plano,
        'renda': renda,
        'gastos_essenciais': gastos_essenciais,
        'gastos_nao_essenciais': gastos_nao_essenciais,
        'total_gastos': gastos_essenciais + gastos_nao_essenciais,
        'total_dividas': total_dividas,
        'saldo_atual': saldo_atual,
        'sobra_otimizada': sobra_otimizada,
        'meses_para_quitar': meses_para_quitar,
        'meses_com_renda_extra': meses_com_renda_extra,
        'renda_extra': renda_extra,
        'recomendacoes': recomendacoes,
        'viavel': meses_para_quitar > 0
    }
