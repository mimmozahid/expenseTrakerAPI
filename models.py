from datetime import date

from database import Base
from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String


class Users(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    hash_password = Column(String, nullable=False)

class Transaction(Base):
    __tablename__ = 'transaction'

    id = Column(Integer, primary_key=True, nullable=False)
    title = Column(String)
    amount = Column(Float)
    transaction_type = Column(String)
    category = Column(String)
    date = Column(Date, default=date.today, onupdate=date.today)
    owner_id = Column(Integer, ForeignKey('users.id'))

