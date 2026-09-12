from pydantic import BaseModel


class Product (BaseModel):
    id: int
    name: str
    description: str
    price: float
    quantity: int

class UserRegister (BaseModel):
    email: str
    password: str

class UserLogin (BaseModel):
    email: str
    password: str