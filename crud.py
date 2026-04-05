from sqlalchemy.orm import Session
import models
from sqlalchemy import func
from routes import auth

def create_transaction(db: Session, data):
    new_transaction = models.Transaction(**data.dict())
    db.add(new_transaction)
    db.commit()
    db.refresh(new_transaction)
    return new_transaction

def get_transactions(db: Session):
    return db.query(models.Transaction).all()

def update_transaction(db, id, data):
    transaction = db.query(models.Transaction).filter(models.Transaction.id == id).first()
    
    if not transaction:
        return None
    
    for key, value in data.dict().items():
        setattr(transaction, key, value)

    db.commit()
    db.refresh(transaction)
    return transaction


def delete_transaction(db, id):
    transaction = db.query(models.Transaction).filter(models.Transaction.id == id).first()
    
    if not transaction:
        return None
    
    db.delete(transaction)
    db.commit()
    return {"message": "Deleted successfully"}

def filter_transactions(db, type=None, category=None):
    query = db.query(models.Transaction)

    if type:
        query = query.filter(models.Transaction.type == type)

    if category:
        query = query.filter(models.Transaction.category == category)

    return query.all()


def get_total_income(db):
    total = db.query(func.sum(models.Transaction.amount))\
        .filter(models.Transaction.type == "income")\
        .scalar()
    
    return total or 0

def get_total_expense(db):
    total = db.query(func.sum(models.Transaction.amount))\
        .filter(models.Transaction.type == "expense")\
        .scalar()
    
    return total or 0

def get_balance(db):
    income = get_total_income(db)
    expense = get_total_expense(db)
    
    return income - expense


def category_summary(db):
    data = db.query(
        models.Transaction.category,
        func.sum(models.Transaction.amount).label("total")
    ).group_by(models.Transaction.category).all()

    return data


def create_user(db, user):
    hashed = auth.hash_password(user.password)

    new_user = models.User(
        email=user.email,
        password=hashed
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def login_user(db, user):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()

    if not db_user:
        return None

    if not auth.verify_password(user.password, db_user.password):
        return None

    token = auth.create_access_token({"sub": user.email})

    return {"access_token": token, "token_type": "bearer"}


def create_transaction(db: Session, transaction, user_id):
    db_transaction = models.Transaction(
        **transaction.dict(),
        user_id=user_id
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction


def get_transactions(db: Session, user_id):
    return db.query(models.Transaction).filter(
        models.Transaction.user_id == user_id
    ).all()