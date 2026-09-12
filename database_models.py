from sqlalchemy.ext.declarative import declarative_base

from sqlalchemy import Column, Integer, String, Float

from sqlalchemy import DateTime

from datetime import datetime , timezone

Base = declarative_base()

class Product (Base):

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String)
    price = Column(Float)
    quantity = Column(Integer)

class User (Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(String ,default="user")
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)

class Session(Base):
    __tablename__ = "sessions"

    session_id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    created_at = Column(
        DateTime(timezone=True), default=datetime.now(timezone.utc)
        )

