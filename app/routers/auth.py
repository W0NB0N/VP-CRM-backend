from datetime import timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from app.database import get_db
from app.models.admin import Admin
from app.schemas.auth import Token, TokenData, AdminCreate
from app.utils.security import verify_password, create_access_token, get_password_hash
from app.config import settings

router = APIRouter(prefix="/auth", tags=["authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")

def get_current_admin(
    token: Annotated[str, Depends(oauth2_scheme)], 
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
        
    admin = db.query(Admin).filter(Admin.username == token_data.username).first()
    if admin is None:
        raise credentials_exception
    return admin

@router.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], 
    db: Session = Depends(get_db)
):
    # Ensure default admin exists
    admin = db.query(Admin).filter(Admin.username == form_data.username).first()
    
    # Auto-create admin if no admins exist and using default credentials (simple bootstrapper)
    # In a real app, this should be a separate script, but acceptable for this scope
    if not admin and form_data.username == settings.ADMIN_USERNAME:
        existing_admins = db.query(Admin).count()
        if existing_admins == 0:
            hashed_pw = get_password_hash(settings.ADMIN_PASSWORD)
            new_admin = Admin(username=settings.ADMIN_USERNAME, password_hash=hashed_pw)
            db.add(new_admin)
            db.commit()
            db.refresh(new_admin)
            admin = new_admin
    
    if not admin or not verify_password(form_data.password, admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": admin.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me")
async def read_users_me(
    current_admin: Annotated[Admin, Depends(get_current_admin)]
):
    return {"username": current_admin.username, "id": current_admin.id}

from app.schemas.core import ChangePassword

@router.post("/change-password")
async def change_password(
    password_data: ChangePassword,
    current_admin: Annotated[Admin, Depends(get_current_admin)],
    db: Session = Depends(get_db)
):
    if not verify_password(password_data.current_password, current_admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect password"
        )
    
    current_admin.password_hash = get_password_hash(password_data.new_password)
    db.commit()
    return {"message": "Password updated successfully"}
