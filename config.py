"""
Configurações do banco de dados MySQL
Em produção (Railway), as variáveis de ambiente sobrescrevem os valores locais.
"""
import os

DB_CONFIG = {
    'host':     os.environ.get('MYSQLHOST',     'localhost'),
    'user':     os.environ.get('MYSQLUSER',     'root'),
    'password': os.environ.get('MYSQLPASSWORD', 'Hijau-2025'),
    'database': os.environ.get('MYSQLDATABASE', 'saidadivida'),
    'port':     int(os.environ.get('MYSQLPORT', 3306)),
    'charset':  'utf8mb4'
}

SECRET_KEY = os.environ.get('SECRET_KEY', 'troque-esta-chave-em-producao-1234567890')
DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
