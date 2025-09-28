# database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# SQLite database URL: "sqlite:///./<filename>.db"
# "./todo.db" means the database file is created in the project root
SQLALCHEMY_DATABASE_URL = (
    "sqlite:////Users/elainewang/workspace/practice-server/todo.db"
)

# Create Engine: For SQLite, we need check_same_thread=False
# (SQLite is single-threaded by default)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},  # Required only for SQLite
)

# Create SessionLocal: A factory for database sessions (each request gets a new session)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class: All ORM models will inherit from this
Base = declarative_base()


# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
