from fastapi import Depends , FastAPI
from models import Product
from database import SessionLocal, engine
import database_models
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from auth import hash_password
from models import UserRegister
from fastapi import Response
from auth import verify_password
import uuid
from models import UserLogin
from datetime import datetime, timedelta, timezone
from fastapi import Cookie


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

database_models.Base.metadata.create_all(bind=engine)

@app.get("/")

def greet():
    return "welcome to the server"


products = [
    Product( id = 1,name =  "phone",description =  "budget phone",price =  10.99,quantity = 100),
    Product( id = 2,name =  "laptop",description =  "gaming laptop",price =  1000.99,quantity = 50),
    Product( id = 5,name =  "tablet",description =  "android tablet",price =  200.99,quantity = 75),
    Product( id = 8,name =  "headphones",description =  "wireless headphones",price =  50.99,quantity = 200),
]


def get_db():
    
        db = SessionLocal()

        try:
            yield db
        finally:
            db.close()

def init_db():

    db = SessionLocal()

    count = db.query(database_models.Product).count()
    if count == 0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))

        db.commit()
    db.close()
init_db()

def get_current_user(session_id: str = Cookie(None), db: Session = Depends(get_db)):
    if not session_id:
        return None

    session = db.query(database_models.Session).filter(database_models.Session.session_id == session_id).first()
    if not session:
        return None

    user = db.query(database_models.User).filter(database_models.User.id == session.user_id).first()
    return user

@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    db_products = db.query(database_models.Product).all()

    return db_products




@app.get("/products/{id}")
def get_products_by_id(id: int , db: Session = Depends(get_db)):
    db_prodcuts = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_prodcuts:
        return db_prodcuts

    return "Product Not Found"


@app.post("/product")

def add_product(product : Product , db: Session = Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return product

@app.put("/product")

def update_product(id : int , product : Product , db: Session = Depends(get_db)):

    db_prodcuts = db.query(database_models.Product).filter(database_models.Product.id == id).first()

    if db_prodcuts:
        db_prodcuts.name = product.name
        db_prodcuts.description = product.description
        db_prodcuts.price = product.price
        db_prodcuts.quantity = product.quantity
        db.commit()
        return "Updated succesfully"

    else:
        return "Product Not Found"

@app.delete("/product")

def delete_product(id : int, db : Session = Depends(get_db)):
    db_products = db.query(database_models.Product).filter(database_models.Product.id == id).first()

    if db_products:
        db.delete(db_products)
        db.commit()
        return "Deleted Succesfully"

    else:
        return "Error occured"

@app.post("/register")
def register_user(user: UserRegister, db: Session = Depends(get_db)):

    existing = db.query(database_models.User).filter(database_models.User.email == user.email).first()

    if existing:
        return "User already exists"

    new_user = database_models.User(
        email = user.email,
        password_hash = hash_password(user.password)
    )

    db.add(new_user)
    db.commit()

    return "Registered Successfully"
    
@app.post("/login")
def login_user(user: UserLogin, response: Response, db: Session = Depends(get_db)):

    existing = db.query(database_models.User).filter(database_models.User.email == user.email).first()

    if not existing:
        return "Invalid credentials"

    if not verify_password(user.password, existing.password_hash):
        return "Invalid credentials"

    session_id = str(uuid.uuid4())

    new_session = database_models.Session(
        session_id = session_id,
        user_id = existing.id,
        
    )

    db.add(new_session)
    db.commit()

    expires = datetime.now(timezone.utc) + timedelta(days=1)
    response.set_cookie(key="session_id" , value=session_id, httponly=True, expires=expires)

    return "Logged in successfully"

@app.get("/me")

def me(current_user = Depends(get_current_user)):

    if not current_user:
        return "Not Authenticated"

    return {
        "id": current_user.id,
        "email": current_user.email,
        "role": current_user.role
    }

@app.delete("/logout")
def logout_user(
    response: Response,
    session_id: str = Cookie(None),
    db: Session = Depends(get_db)
):
    if session_id is None:
        return "No active session"

    session = db.query(database_models.Session).filter(
        database_models.Session.session_id == session_id
    ).first()

    if session:
        db.delete(session)
        db.commit()

    response.delete_cookie("session_id")

    return "Logged out successfully"