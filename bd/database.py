from sqlalchemy import create_engine
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

databaseUrl = "postgresql://neondb_owner:npg_4zDxU8AuEMRv@ep-silent-feather-amj0o05d-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require"

engine = create_engine(databaseUrl, echo=True)

Session = sessionmaker(bind=engine)

Base = declarative_base()