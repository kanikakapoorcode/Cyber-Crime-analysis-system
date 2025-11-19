from database import SessionLocal
from crud import get_crimes
db = SessionLocal()
crimes = get_crimes(db)
print('Crimes from CRUD:', len(crimes))
db.close()
