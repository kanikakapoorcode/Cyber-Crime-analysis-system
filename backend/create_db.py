from sqlalchemy import create_engine
from models import Base
from config import DATABASE_URL

engine = create_engine(DATABASE_URL)

# Drop all tables
Base.metadata.drop_all(bind=engine)

# Create all tables
Base.metadata.create_all(bind=engine)

print("Database recreated successfully!")
