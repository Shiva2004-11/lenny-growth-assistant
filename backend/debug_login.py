import sys
import os

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database.database import SessionLocal
from app.database.models import User
from app.core.security import verify_password

def debug_login(username_or_email, password):
    db = SessionLocal()
    try:
        if "@" in username_or_email:
            user = db.query(User).filter(User.email == username_or_email).first()
            print(f"Email query for '{username_or_email}': found={user is not None}")
        else:
            user = db.query(User).filter(User.username == username_or_email).first()
            print(f"Username query for '{username_or_email}': found={user is not None}")
        
        if user is None:
            print("User is None")
            return
            
        print(f"User is_active: {user.is_active}")
        pwd_ok = verify_password(password, user.password_hash)
        print(f"Password check: {pwd_ok}")
    finally:
        db.close()

if __name__ == "__main__":
    debug_login("Shiva", "Shiva@123")
    debug_login("shiva2004@gmail.com", "Shiva@123")
