
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from database import SessionLocal
import database_models

from models import UserRegister, UserLogin
from auth import hash_password, verify_password
from jwt_auth import create_access_token, verify_access_token

from fastapi import FastAPI
from models import Token


security = HTTPBearer()
app = FastAPI()

# DATABASE DEPENDENCY
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# REGISTER
@app.post("/register")
def register_user(
    user: UserRegister,
    db: Session = Depends(get_db)
):

    existing = db.query(database_models.User).filter(
        database_models.User.email == user.email
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="User already exists"
        )

    new_user = database_models.User(
        email=user.email,
        password_hash=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()

    return {"message": "Registered successfully"}


# LOGIN
@app.post("/login" , response_model=Token)
def login_user(
    user: UserLogin,
    db: Session = Depends(get_db)
):

    existing = db.query(database_models.User).filter(
        database_models.User.email == user.email
    ).first()

    if not existing:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    if not verify_password(user.password, existing.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    access_token = create_access_token(
        data={"sub": existing.email}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# GET CURRENT USER
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    payload = verify_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    email = payload.get("sub")

    if not email:
        raise HTTPException(
            status_code=401,
            detail="Invalid token payload"
        )

    current_user = db.query(database_models.User).filter(
        database_models.User.email == email
    ).first()

    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return current_user


# PROTECTED ROUTE
@app.get("/me")
def me(
    current_user = Depends(get_current_user)
):

    return {
        "id": current_user.id,
        "email": current_user.email,
        "role": current_user.role
    }


# LOGOUT
@app.delete("/logout")
def logout_user(
    current_user = Depends(get_current_user)
):

    return {
        "message": "Logged out successfully. Discard your access token."
    }
