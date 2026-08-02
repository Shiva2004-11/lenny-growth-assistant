import sys
import os

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database.database import SessionLocal
from app.services.auth_service import login_user
from fastapi import HTTPException

def test_direct_login(username, password):
    db = SessionLocal()
    try:
        response = login_user(username, password, db)
        print(f"Success! token: {response.access_token[:10]}...")
    except HTTPException as e:
        print(f"Failed! error: {e.detail} (Status: {e.status_code})")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("Testing username login:")
    test_direct_login("Shiva", "Shiva@123")
    print("\nTesting email login:")
    test_direct_login("shiva2004@gmail.com", "Shiva@123")
