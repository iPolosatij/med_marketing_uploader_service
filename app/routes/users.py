from fastapi import APIRouter, Depends, HTTPException, Form
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.auth import authenticate_user, create_access_token, security
from app.schemas import Token

router = APIRouter()

@router.post("/login", response_model=Token)
async def login_for_access_token(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = authenticate_user(db, username, password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me")
async def read_users_me(
    credentials: HTTPBearer = Depends(security),
    db: Session = Depends(get_db)
):
    from app.auth import get_current_user
    current_user = await get_current_user(credentials, db)
    return {
        "id": current_user.id,
        "username": current_user.username,
        "is_admin": current_user.is_admin
    }

@router.post("/reset-admin")
async def reset_admin_password(db: Session = Depends(get_db)):
    """Эндпоинт для сброса пароля администратора (только для разработки)"""
    from app.auth import get_password_hash
    
    admin = db.query(User).filter(User.username == "admin").first()
    if admin:
        admin.hashed_password = get_password_hash("!QA2ws3ed")
        db.commit()
        return {"message": "Admin password reset to !QA2ws3ed"}
    else:
        # Создаем администратора
        admin_user = User(
            username="admin",
            hashed_password=get_password_hash("!QA2ws3ed"),
            is_admin=1
        )
        db.add(admin_user)
        db.commit()
        return {"message": "Admin user created with password !QA2ws3ed"}