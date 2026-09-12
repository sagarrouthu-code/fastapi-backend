from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

db_url = "postgresql://postgres:sagar123@localhost:5432/fastapi_db"

engine = create_engine(db_url)

SessionLocal = sessionmaker(autoflush= False , bind = engine )