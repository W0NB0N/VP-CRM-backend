import os
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    PROJECT_NAME: str = "Vision Point CRM"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Database
    # We want the DB to be in the root data/ folder
    # server/app/config.py -> .../server/ -> .../projects/vision-point-crm/ -> data/
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    DATABASE_URL: str = f"sqlite:///{DATA_DIR}/vision_point.db"
    
    # Turso Database Integration
    TURSO_DATABASE_URL: str | None = None
    TURSO_AUTH_TOKEN: str | None = None

    @property
    def FINAL_DATABASE_URL(self) -> str:
        """
        Returns the Turso URL if configured, otherwise falls back to local SQLite.
        renamed to avoid conflict with the pydantic field DATABASE_URL if it was static,
        but since we are using a property, we can't shadow the field easily if it was defined above.
        Actually, Pydantic BaseSettings fields are usually static. 
        Let's modify how we access it. 
        """
        # Check if we are on Windows - if so, force local SQLite because 
        # libsql-experimental driver is not supported on Windows
        import sys
        if sys.platform == "win32":
            return self.DATABASE_URL
            
        if self.TURSO_DATABASE_URL and self.TURSO_AUTH_TOKEN:
             # Construct libSQL URL for SQLAlchemy
             # expected format: sqlite+libsql://dbname.turso.io
             
             # If the user provided URL starts with libsql://, change it to sqlite+libsql://
             url = self.TURSO_DATABASE_URL
             if url.startswith("libsql://"):
                 url = "sqlite+" + url
             
             return f"{url}?secure=true"
             
        return self.DATABASE_URL
    
    # Security
    SECRET_KEY: str = "changeme_in_production_secret_key_12345" # TODO: Change in prod
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 # 24 hours
    
    # Admin Defaults (initially)
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123" # Initial password

    class Config:
        env_file = ".env"

settings = Settings()

# Ensure data directory exists
os.makedirs(settings.DATA_DIR, exist_ok=True)
