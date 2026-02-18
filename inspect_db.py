from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from models import UserDB
import sys

# Add project root to path
sys.path.append('.')

DATABASE_URL = "sqlite:///./sql_app.db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def inspect_users():
    db = SessionLocal()
    try:
        users = db.query(UserDB).all()
        print(f"Found {len(users)} users:")
        print("-" * 50)
        print(f"{'ID':<38} | {'Name':<20} | {'Email':<30} | {'Age'}")
        print("-" * 50)
        for user in users:
            print(f"{user.id:<38} | {user.name:<20} | {user.email:<30} | {user.age}")
    finally:
        db.close()

if __name__ == "__main__":
    inspect_users()
