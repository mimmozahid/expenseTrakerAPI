from test.test_main import client
from fastapi import status
from main import app
from router.auth import ger_current_user
from database import engin, SessionLocal
from models import Transaction
from datetime import date

def override_get_current_user():
    return {
        'id':1,
        'username': 'testuser'
    }

app.dependency_overrides[ger_current_user] = override_get_current_user

def test_read_all_transaction():
    response = client.get("/transactions")

    assert response.status_code == status.HTTP_200_OK


def test_transaction():
    db = SessionLocal()
    db.query(Transaction).filter(Transaction.id == 99).delete()
    db.commit()

    todo = Transaction(
        id=99,
        title="testing",
        amount=100.0,
        transaction_type="nothing",
        category="nothing",
        date=date(2026, 12, 29),
        owner_id=1
    )
    db.add(todo)
    db.commit()
    db.close()


def test_read_specific_transaction():
    response = client.get("/transaction/99")

    assert response.status_code == status.HTTP_200_OK



def test_create_transaction():

    db = SessionLocal()
    db.query(Transaction).filter(Transaction.id == 0).delete()
    db.commit()

    request_data = {
        "id": 0,
        "title": "string",
        "amount": 1,
        "transaction_type": "string",
        "category": "string"
    }
    response = client.post("/transaction", json=request_data)
    
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json() == {"message":"Transaction Created Successfully"}

def test_update_transaction():

    request_data = {
        "transaction_type": "updated_type"
    }
    response = client.put("/update/transaction/99", json=request_data)
    
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'message':'Transaction update successfully'}


def test_delete_todos():
    response = client.delete("/delete/99")
    
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"message":"Transaction deleted Successfully"}