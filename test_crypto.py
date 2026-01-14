import bcrypt
try:
    print("Testing bcrypt directly...")
    hashed = bcrypt.hashpw(b"admin123", bcrypt.gensalt())
    print(f"Bcrypt success: {hashed}")
except Exception as e:
    print(f"Bcrypt direct error: {e}")

from passlib.context import CryptContext
try:
    print("Testing passlib...")
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    h = pwd_context.hash("admin123")
    print(f"Passlib success: {h}")
except Exception as e:
    print(f"Passlib error: {e}")
