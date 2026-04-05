from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import crud, schemas
from database import SessionLocal
from fastapi import HTTPException
from routes.auth import get_current_user
from routes.auth import get_current_user
from fastapi import Depends
router = APIRouter(prefix="/transactions", tags=["Transactions"])

# DB connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# CREATE
@router.post("/")
def create_transaction(data: schemas.TransactionCreate, db: Session = Depends(get_db)):
    return crud.create_transaction(db, data)

# GET ALL
@router.get("/")
def read_transactions(db: Session = Depends(get_db)):
    return crud.get_transactions(db)


@router.put("/{id}")
def update_transaction(id: int, data: schemas.TransactionCreate, db: Session = Depends(get_db)):
    updated = crud.update_transaction(db, id, data)
    
    if not updated:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return updated


@router.delete("/{id}")
def delete_transaction(id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_transaction(db, id)
    
    if not deleted:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return deleted


from typing import Optional

@router.get("/filter/")
def filter_data(
    type: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return crud.filter_transactions(db, type, category)

@router.get("/summary/income")
def total_income(db: Session = Depends(get_db)):
    return {"total_income": crud.get_total_income(db)}

@router.get("/summary/expense")
def total_expense(db: Session = Depends(get_db)):
    return {"total_expense": crud.get_total_expense(db)}


@router.get("/summary/balance")
def balance(db: Session = Depends(get_db)):
    return {"balance": crud.get_balance(db)}

@router.get("/summary/category")
def category_data(db: Session = Depends(get_db)):
    return crud.category_summary(db)


@router.get("/")
def get_transactions(
    db: Session = Depends(get_db),
    user: str = Depends(get_current_user)
):
    return crud.get_transactions(db)

@router.post("/")
def create_transaction(
    transaction: schemas.TransactionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return crud.create_transaction(db, transaction, current_user.id)


@router.get("/")
def get_transactions(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return crud.get_transactions(db, current_user.id)