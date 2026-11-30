
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from database import SessionLocal
import database_models

from models import UserRegister, UserLogin, Token, Product
from auth import hash_password, verify_password
from jwt_auth import create_access_token, verify_access_token

import os
from fastapi import Request
from starlette.middleware.sessions import SessionMiddleware
from oauth import oauth

from authlib.integrations.base_client import OAuthError


security = HTTPBearer()
app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SESSION_SECRET_KEY"]
)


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
@app.post("/login", response_model=Token)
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

    if not existing.password_hash or not verify_password(user.password, existing.password_hash ):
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


# RBAC
def require_admin(
    current_user = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin privileges required"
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


# ADMIN DASHBOARD
@app.get("/admin")
def admin_dashboard(
    current_user = Depends(require_admin)
):
    return {
        "message": f"Welcome to the admin dashboard, {current_user.email}!"
    }


# GET ALL PRODUCTS
@app.get("/products")
def get_products(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    products = db.query(database_models.Product).all()

    return products


# GET PRODUCT BY ID
@app.get("/products/{id}")
def get_product_by_id(
    id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    product = db.query(database_models.Product).filter(
        database_models.Product.id == id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


# ADD PRODUCT - ADMIN ONLY
@app.post("/product")
def add_product(
    product: Product,
    db: Session = Depends(get_db),
    admin = Depends(require_admin)
):
    existing = db.query(database_models.Product).filter(
        database_models.Product.id == product.id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Product already exists"
        )

    new_product = database_models.Product(
        **product.model_dump()
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product


# UPDATE PRODUCT - ADMIN ONLY
@app.put("/product")
def update_product(
    id: int,
    product: Product,
    db: Session = Depends(get_db),
    admin = Depends(require_admin)
):
    existing = db.query(database_models.Product).filter(
        database_models.Product.id == id
    ).first()

    if not existing:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    existing.name = product.name
    existing.description = product.description
    existing.price = product.price
    existing.quantity = product.quantity

    db.commit()
    db.refresh(existing)

    return existing


# DELETE PRODUCT - ADMIN ONLY
@app.delete("/product")
def delete_product(
    id: int,
    db: Session = Depends(get_db),
    admin = Depends(require_admin)
):
    existing = db.query(database_models.Product).filter(
        database_models.Product.id == id
    ).first()

    if not existing:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    db.delete(existing)
    db.commit()

    return {"message": "Product deleted successfully"}


# GOOGLE LOGIN
@app.get("/auth/google")
async def google_login(request: Request):

    redirect_uri = (
        "http://localhost:8000/auth/google/callback"
    )

    return await oauth.google.authorize_redirect(
        request,
        redirect_uri
    )


@app.get("/auth/google/callback")
async def google_callback(
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        token = await oauth.google.authorize_access_token(request)

    except OAuthError:
        raise HTTPException(
            status_code=400,
            detail="Google authentication failed"
        )

    user_info = token.get("userinfo")

    if not user_info or not user_info.get("email_verified"):
        raise HTTPException(
            status_code=401,
            detail="Google identity verification failed"
        )

    google_id = user_info.get("sub")
    email = user_info.get("email")

    if not google_id or not email:
        raise HTTPException(
            status_code=401,
            detail="Invalid Google identity"
        )

    # CHECK EXISTING GOOGLE USER
    existing = db.query(database_models.User).filter(
        database_models.User.google_id == google_id
    ).first()

    # REGISTER NEW GOOGLE USER
    if not existing:

        email_exists = db.query(database_models.User).filter(
            database_models.User.email == email
        ).first()

        if email_exists:
            raise HTTPException(
                status_code=409,
                detail="Email already registered. Account linking required."
            )

        existing = database_models.User(
            email=email,
            google_id=google_id,
            password_hash=None,
            role="user",
            email_verified=True
        )

        db.add(existing)
        db.commit()
        db.refresh(existing)

    # GENERATE OUR JWT
    access_token = create_access_token(
        data={"sub": existing.email}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }