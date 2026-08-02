import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database.database import SessionLocal
from app.database.models import User

def check_username():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        for u in users:
            print(f"Iter User: id={u.id}, username='{u.username}'")
        
        # Method 1
        u1 = db.query(User).filter(User.username == "Shiva").first()
        print(f"Query User.username == 'Shiva': {u1 is not None}")

        # Method 2
        u2 = db.query(User).filter(User.raw_user_meta_data["username"].astext == "Shiva").first()
        print(f"Query User.raw_user_meta_data['username'].astext == 'Shiva': {u2 is not None}")

        # Method 3
        # In python, does `.cast(String)` add quotes?
        # Let's print the actual SQL
        q = db.query(User).filter(User.username == "Shiva")
        print(f"SQL: {str(q.statement.compile(compile_kwargs={'literal_binds': True}))}")
        
    finally:
        db.close()

if __name__ == "__main__":
    check_username()
