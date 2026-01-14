from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

@app.on_event("startup")
async def startup_event():
    from app.config import settings
    db_url = settings.FINAL_DATABASE_URL
    if "libsql" in db_url:
        print(f"🚀 Connected to Turso Database: {db_url.split('@')[0].split('//')[1] if '@' in db_url else 'Remote'}")
    else:
        print(f"📁 Connected to Local SQLite: {db_url}")

# CORS Middleware
origins = [
    "http://localhost:5173", # Vite default
    "http://127.0.0.1:5173",
    "http://localhost:8080", # New Lovable frontend
    "*" # For development convenience
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Welcome to Vision Point CRM API"}

from app.routers import auth, customers, sales, cashbook, settings
from app.database import Base, engine
from app import models

# Create tables
Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(customers.router)
app.include_router(sales.router)
app.include_router(cashbook.router)
app.include_router(settings.router)
