from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))
from db.database import get_connection

# Configuration JWT
SECRET_KEY   = "sanad-ai-secret-tunisia-2026"
ALGORITHM    = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 heures

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# --- Utilitaires mots de passe ---
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

# --- Utilitaires JWT ---
def create_token(data: dict) -> str:
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré"
        )

# --- Base de données utilisateurs ---
def get_user(username: str) -> Optional[dict]:
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = %s", (username,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return {
            "id": row[0], "username": row[2],
            "password_hash": row[3], "role": row[4], "wilaya": row[5]
        }
    return None

def create_user(username: str, password: str, role: str = "nurse", wilaya: str = "Tunis"):
    conn = get_connection()
    cur  = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO users (username, password_hash, role, wilaya)
            VALUES (%s, %s, %s, %s)
        """, (username, hash_password(password), role, wilaya))
        conn.commit()
        print(f"✅ Utilisateur créé : {username} ({role})")
    except Exception as e:
        print(f"❌ Erreur : {e}")
    finally:
        cur.close()
        conn.close()

def authenticate_user(username: str, password: str) -> Optional[dict]:
    user = get_user(username)
    if not user:
        return None
    if not verify_password(password, user["password_hash"]):
        return None
    return user

def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    payload = decode_token(token)
    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="Token invalide")
    user = get_user(username)
    if not user:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable")
    return user

def require_role(role: str):
    def checker(user: dict = Depends(get_current_user)):
        if user["role"] != role and user["role"] != "admin":
            raise HTTPException(status_code=403, detail="Accès refusé")
        return user
    return checker

# --- Créer des utilisateurs par défaut ---
if __name__ == "__main__":
    create_user("admin",    "sanad2026",    role="admin",   wilaya="Tunis")
    create_user("infirmier","infirmier123", role="nurse",   wilaya="Gafsa")
    create_user("ministre", "ministre123",  role="minister",wilaya="Tunis")
    print("\n✅ Utilisateurs créés !")
    print("   admin     / sanad2026")
    print("   infirmier / infirmier123")
    print("   ministre  / ministre123")