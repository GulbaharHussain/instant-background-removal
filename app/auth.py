# app/auth.py - SIMPLE WORKING VERSION
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import psycopg2
from psycopg2.extras import RealDictCursor
import hashlib
import secrets
from datetime import datetime, timedelta
import jwt

DATABASE_URL = 'postgresql://postgres:postgres123@localhost:5432/bgremover_db'

# JWT settings
SECRET_KEY = 'your-secret-key-change-in-production'
ALGORITHM = 'HS256'

router = APIRouter()

class UserSignup(BaseModel):
    email: str
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: str
    password: str

def get_db_connection():
    try:
        conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
        return conn
    except Exception as e:
        print(f'Database connection failed: {e}')
        return None

def hash_password(password: str) -> str:
    """Simple password hashing using SHA-256"""
    salt = "bg_remover_salt"  # Simple salt for demo
    return hashlib.sha256((password + salt).encode()).hexdigest()

@router.post('/signup')
def signup(user: UserSignup):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail='Database connection failed')
    
    try:
        # Check if user already exists
        with conn.cursor() as cur:
            cur.execute('SELECT id FROM users WHERE email = %s', (user.email,))
            if cur.fetchone():
                raise HTTPException(status_code=400, detail='Email already registered')
            
            # Hash password
            hashed_password = hash_password(user.password)
            
            # Create user
            cur.execute(
                'INSERT INTO users (email, password, full_name) VALUES (%s, %s, %s) RETURNING id',
                (user.email, hashed_password, user.full_name)
            )
            user_id = cur.fetchone()['id']
            conn.commit()
            
            return {
                'message': 'User created successfully',
                'user_id': user_id,
                'email': user.email
            }
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f'Registration failed: {str(e)}')
    finally:
        conn.close()

@router.post('/login')
def login(user: UserLogin):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail='Database connection failed')
    
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM users WHERE email = %s', (user.email,))
            db_user = cur.fetchone()
            
            if not db_user:
                raise HTTPException(status_code=401, detail='Invalid email or password')
            
            # Verify password
            hashed_input = hash_password(user.password)
            if hashed_input != db_user['password']:
                raise HTTPException(status_code=401, detail='Invalid email or password')
            
            # Create JWT token
            token_data = {
                'user_id': db_user['id'],
                'email': db_user['email'],
                'exp': datetime.utcnow() + timedelta(hours=24)
            }
            token = jwt.encode(token_data, SECRET_KEY, algorithm=ALGORITHM)
            
            return {
                'access_token': token,
                'token_type': 'bearer',
                'user_id': db_user['id'],
                'email': db_user['email'],
                'full_name': db_user.get('full_name', '')
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f'Login failed: {str(e)}')
    finally:
        conn.close()

@router.get('/verify-db')
def verify_db():
    """Check if database connection works"""
    conn = get_db_connection()
    if conn:
        conn.close()
        return {'status': 'Database connected successfully'}
    else:
        raise HTTPException(status_code=500, detail='Database connection failed')