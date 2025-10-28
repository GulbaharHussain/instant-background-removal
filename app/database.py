# -*- coding: utf-8 -*-
import psycopg2
from psycopg2.extras import RealDictCursor

DATABASE_URL = 'postgresql://postgres:postgres123@localhost:5432/bgremover_db'

def get_db_connection():
    try:
        conn = psycopg2.connect(
            DATABASE_URL,
            cursor_factory=RealDictCursor
        )
        return conn
    except Exception as e:
        print(f'Database connection failed: {e}')
        return None

if __name__ == '__main__':
    conn = get_db_connection()
    if conn:
        print('✅ PostgreSQL connected successfully!')
        conn.close()
    else:
        print('❌ Database connection failed')
