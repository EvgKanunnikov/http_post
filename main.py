from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer
from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session

class Base(DeclarativeBase): pass

class Numbers(Base):
    __tablename__ = "saved_numbers"

    idx = Column(Integer, primary_key=True, index=True)
    num = Column(Integer, unique=True)

SQLALCHEMY_DATABASE_URL = "postgresql://evg:12345@localhost/my_db"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
Base.metadata.create_all(bind=engine)
SessionLocal = sessionmaker(autoflush=False, bind=engine)


app = FastAPI()

class NumberInput(BaseModel):
    number: int

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/")
async def process_number(data: NumberInput, db: Session = Depends(get_db)):
    saved_num = db.query(Numbers).filter(Numbers.num == data.number).first()
    if (saved_num != None):
        return {"ERROR_1": "This number has already arrived"}

    exist_bigger = db.query(Numbers).filter(Numbers.num == (data.number+1)).first()
    if (exist_bigger != None):
        return {"ERROR_2": "There is already a number 1 higher in the database."}

    d = Numbers(num=data.number)

    db.add(d)
    db.commit()

    return {"received_number": data.number, "new_number": new_num(data.number)}


def new_num(num):
    return num+1
