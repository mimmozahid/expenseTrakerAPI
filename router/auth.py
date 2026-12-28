from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from database import SessionLocal
from pydantic import BaseModel, Field
from typing import Annotated, Optional
from models import Users
from fastapi.responses import JSONResponse

router = APIRouter()

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="/auth/login")

SECRET_KEY = 'f8afbd608e972413035c48184ed109e7a9f8a68cc9dd6f18563aa1bf0564dd4d'
ALGORITHM = 'HS256'

def get_db ():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

class Create_user(BaseModel):
    username: Annotated[str, Field(...)]
    email: Annotated[str, Field(...)]
    password: Annotated[str, Field(...)]

class Update_user(BaseModel):
    username: Annotated[Optional[str], Field(default=None)]
    email: Annotated[Optional[str], Field(default=None)]


@router.post("/auth/register")
def create_user(db: db_dependency, new_user: Create_user):

    existing_user = db.query(Users).filter((Users.username == new_user.username) | (Users.email == new_user.email)).first()
    if existing_user:
        raise HTTPException(status_code=409, detail="Username or email already exists")

    user_model = Users(
        username=new_user.username,
        email=new_user.email,
        hash_password=bcrypt_context.hash(new_user.password),
    )

    db.add(user_model)
    db.commit()
    raise HTTPException (status_code=201, detail='user register successfully')

def authenticate_user (username, password, db):
    user = db.query(Users).filter(Users.username == username).first()

    if user is None or not bcrypt_context.verify(password, user.hash_password):
        return None
    return user


def create_access_token( username: str, user_id: int, expires_delta: timedelta,):

    payload = {
        "sub": username,
        "id": user_id,
        "exp": datetime.now(timezone.utc) + expires_delta
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def ger_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, ALGORITHM)
        username:str = payload.get('sub')
        user_id:str = payload.get('id')
        if username is None or user_id is None:
            raise HTTPException (status_code=404, detail="User Not Found")
        return {'username':username, 'id':user_id}
    except:
        raise HTTPException (status_code=404, detail="User Not Found")


@router.post("/auth/login")
def login_user(db: db_dependency, form_data: Annotated[OAuth2PasswordRequestForm, Depends()],):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=401,detail="Invalid username or password")

    token = create_access_token(user.username, user.id, timedelta(minutes=30))
    return {"access_token": token, "token_type": "bearer"}
