from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

# Determine if we are using Turso or local SQLite
db_url = settings.FINAL_DATABASE_URL
connect_args = {}

if "libsql" in db_url and settings.TURSO_AUTH_TOKEN:
    # Turso connection
    connect_args = {"auth_token": settings.TURSO_AUTH_TOKEN}
else:
    # Local SQLite
    connect_args = {"check_same_thread": False}

engine = create_engine(
    db_url, 
    connect_args=connect_args
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
