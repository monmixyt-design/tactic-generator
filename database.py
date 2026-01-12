import psycopg2
from psycopg2.extras import DictCursor

def get_db_connection():
    conn_str = "postgresql://neondb_owner:npg_KLDJyO7h0FjP@ep-twilight-haze-ah3etlo7.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
    
    conn = psycopg2.connect(conn_str)
    return conn