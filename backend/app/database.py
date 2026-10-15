import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker

# Load environment variables from backend/.env
env_path = Path(__file__).resolve().parent.parent / ".env"

# tells Python to find and read a .env file and load its values into the current Python process's environment.
load_dotenv(env_path)

# Build the database connection URL
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME"),
)

# Create SQLAlchemy engine
# The Engine provides a connection to PostgreSQL
engine = create_engine(DATABASE_URL)

# Create database session factory
# setting up a session factory that we can reuse later throughout your Career Research Platform.
SessionLocal = sessionmaker(bind=engine)