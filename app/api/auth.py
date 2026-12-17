from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password, get_current_user
from app.models.user import User
from app.schemas.auth import Token
from app.schemas.user import UserCreate, UserOut

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

@router.post("/register",status_code=status.HTTP_201_CREATED , response_model=UserOut)
def register_user(user_in: UserCreate, db: Session = Depends(get_db)):
    email_normalized = user_in.email.strip().lower()
    stmt = select(User).where(User.email == email_normalized)

    if db.execute(stmt).scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un usuario con este email.",
        )
    
    new_user = User(
        email=email_normalized,
        hashed_password=hash_password(user_in.password),
        full_name=user_in.full_name,
        weight_kg=user_in.weight_kg,
    )
    db.add(new_user)
    try: 
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un usuario con este email."
        )
    db.refresh(new_user)

    return new_user




@router.post("/login", response_model=Token)
def user_login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    email_normalized = form_data.username.strip().lower()
    stmt = select(User).where(User.email == email_normalized)
    user = db.execute(stmt).scalar_one_or_none()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(str(user.id))
    
    return {"access_token": access_token, "token_type": "bearer"}
