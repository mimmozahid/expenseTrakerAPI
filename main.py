from router.auth import ger_current_user
from fastapi import FastAPI, Depends, HTTPException, Query
from database import engin, SessionLocal
import models
from pydantic import BaseModel, Field
from typing import Annotated, Optional
from sqlalchemy.orm import Session
from models import Transaction
from router import auth
from fastapi.responses import JSONResponse

app = FastAPI()
models.Base.metadata.create_all(bind=engin)

class Create_transaction(BaseModel):
    id: Annotated[int, Field(...)]
    title: Annotated[str, Field(..., max_length=100)]
    amount: Annotated[float, Field(..., gt=0)]
    transaction_type: Annotated[str, Field(...)]
    category: Annotated[str, Field(...)]

class Update_transaction(BaseModel):
    title: Annotated[Optional[str], Field(default=None, max_length=100)]
    amount: Annotated[Optional[float], Field(default=None, gt=0)]
    transaction_type: Annotated[Optional[str], Field(default=None)]
    category: Annotated[Optional[str], Field(default=None)]


def get_db ():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(ger_current_user)]

app.include_router(auth.router)


@app.post('/transaction')
def create_transactions(user:user_dependency, db:db_dependency, new_transaction:Create_transaction):
    if user is None:
        raise HTTPException (status_code=401, detail='Failed Authentication')
    
    transaction_model = Transaction(**new_transaction.model_dump(), owner_id = user.get('id'))
    db.add(transaction_model)
    db.commit()

    return JSONResponse(status_code=201,content={"message":"Transaction Created Successfully"})



@app.get('/transactions')
def read_all_transactions(db:db_dependency, user:user_dependency):
    if user is None:
        raise HTTPException (status_code=401, detail='Failed Authentication')
    
    return db.query(Transaction).filter(Transaction.owner_id == user.get('id')).all()


@app.get('/transaction/{transaction_id}')
def read_specific_transaction(user:user_dependency, db: db_dependency, transaction_id: int):
    if user is None:
        raise HTTPException (status_code=401, detail='Failed Authentication')
    
    specific_transaction = db.query(Transaction).filter(Transaction.owner_id == user.get('id')).filter(Transaction.id == transaction_id).first()

    if specific_transaction is not None:
        return specific_transaction
    else:
        raise HTTPException(status_code=404, detail="Transaction not found")


@app.put('/update/transaction/{transaction_id}')
def update_transaction(user:user_dependency, db: db_dependency, transaction_id: int, updata_transaction: Update_transaction):
    if user is None:
        raise HTTPException (status_code=401, detail='Failed Authentication')
        
    specific_transaction = db.query(Transaction).filter(Transaction.owner_id == user.get('id')).filter(Transaction.id == transaction_id).first()
    if specific_transaction is None:
        raise HTTPException(status_code=404, detail='Transaction not found')

    update_data = updata_transaction.model_dump(exclude_unset=True)
    for key,value in update_data.items():
        setattr(specific_transaction, key, value)

    db.commit()
    return JSONResponse(status_code=200, content={'message':'Transaction update successfully'})



@app.delete("/delete/{transaction_id}")
def delete_todos(user:user_dependency, db: db_dependency, transaction_id: int):
    if user is None:
        raise HTTPException (status_code=401, detail='Failed Authentication')
    
    todo = db.query(Transaction).filter(Transaction.owner_id == user.get('id')).filter(Transaction.id == transaction_id).first()

    if todo is None:
        raise HTTPException(status_code=404, detail="Transaction not found")

    db.query(Transaction).filter(Transaction.owner_id == user.get('id')).filter(Transaction.id == transaction_id).delete()

    db.commit()

    return JSONResponse(status_code=200,content={"message":"Transaction deleted Successfully"})



@app.get ("/transactions/filter")
def transaction_filter(db: db_dependency, user: user_dependency,
    transaction_type: Optional[str] = Query(default=None, description="Filter by transaction type"),
    category: Optional[str] = Query(default=None, description="Filter by category"),
    min_amount: Optional[float] = Query(default=None, ge=0), max_amount: Optional[float] = Query(default=None, ge=0)):

    if user is None:
        raise HTTPException(status_code=401, detail="Failed Authentication")

    if min_amount is not None and max_amount is not None and min_amount > max_amount:
        raise HTTPException(status_code=422, detail="min_amount cannot be greater than max_amount")

    filters = [Transaction.owner_id == user.get("id")]

    if transaction_type is not None:
        filters.append(Transaction.transaction_type == transaction_type)
    if category is not None:
        filters.append(Transaction.category == category)
    if min_amount is not None:
        filters.append(Transaction.amount >= min_amount)
    if max_amount is not None:
        filters.append(Transaction.amount <= max_amount)

    return db.query(Transaction).filter(*filters).all()

