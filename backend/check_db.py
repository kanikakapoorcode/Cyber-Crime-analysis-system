from sqlalchemy import create_engine, text
from config import DATABASE_URL
from models import Base

engine = create_engine(DATABASE_URL)

# Ensure tables exist
Base.metadata.create_all(bind=engine)
print("Tables created")

with engine.connect() as conn:
    # List all tables
    result = conn.execute(text("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public';
    """))
    tables = [row[0] for row in result]
    print("Tables:", tables)

    # Check crime count
    result = conn.execute(text("SELECT COUNT(*) FROM crimes;"))
    count = result.fetchone()[0]
    print(f"Crimes count: {count}")

    # Sample data
    if count > 0:
        result = conn.execute(text("SELECT * FROM crimes LIMIT 1;"))
        print("Sample crime:", result.fetchone())
