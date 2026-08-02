import sys
import os

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database.database import SessionLocal
from app.database.models import User

def check_db():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        for user in users:
            print(f"User: id={user.id}, username='{user.username}', email='{user.email}', is_active={user.is_active}")
    finally:
        db.close()

if __name__ == "__main__":
    check_db()
