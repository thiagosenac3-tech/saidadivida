"""
Módulo de conexão com o banco de dados MySQL
"""
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG


def conectar():
    """Retorna uma conexão ativa com o MySQL."""
    try:
        conexao = mysql.connector.connect(**DB_CONFIG)
        if conexao.is_connected():
            return conexao
    except Error as e:
        print(f"[ERRO] Falha ao conectar no MySQL: {e}")
        return None


def executar_query(query, params=None, fetch=False):
    """
    Executa uma query no banco.
    - query: string SQL
    - params: tupla ou dict com parâmetros
    - fetch: True para SELECT (retorna resultados), False para INSERT/UPDATE/DELETE
    Retorna: lista de dicts (se fetch=True) ou o lastrowid (se INSERT)
    """
    conexao = conectar()
    if conexao is None:
        return None

    try:
        cursor = conexao.cursor(dictionary=True)
        cursor.execute(query, params or ())

        if fetch:
            resultado = cursor.fetchall()
            cursor.close()
            conexao.close()
            return resultado
        else:
            conexao.commit()
            last_id = cursor.lastrowid
            cursor.close()
            conexao.close()
            return last_id
    except Error as e:
        print(f"[ERRO] Falha ao executar query: {e}")
        conexao.close()
        return None
