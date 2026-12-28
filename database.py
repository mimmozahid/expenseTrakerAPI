from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

SQL_DATABASE_URL = 'postgresql://postgres.nrvjldudpcygvwoclycz:Mim1212005mim@aws-1-eu-west-3.pooler.supabase.com:5432/postgres'

engin = create_engine(SQL_DATABASE_URL)

SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engin)

Base = declarative_base()
