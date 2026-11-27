import os
import psycopg

def get_connection():
    """Retorna uma conexao com o banco de dados PostgreSQL."""
    db_name = os.getenv("DB_NAME", "bd_final_fmp")
    db_user = os.getenv("DB_USER", "postgres")
    db_password = os.getenv("DB_PASSWORD", "postgres")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")

    return psycopg.connect(
        dbname=db_name,
        user=db_user,
        password=db_password,
        host=db_host,
        port=db_port
    )