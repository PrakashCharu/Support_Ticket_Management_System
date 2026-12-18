from getpass import getpass
from database import SessionLocal
from models import User
from auth import hash_password

def create_admin():
    db = SessionLocal()

    try:
        name = input("Enter administrator name: ").strip()
        email = input("Enter administrator email: ").strip().lower()
        password = getpass("Enter administrator password: ")

        if not name or not email or len(password) < 5:
            print("Invalid details. Name, email and a password of at least 5 characters are required.")
            return

        existing_user = db.query(User).filter(
            User.email == email
        ).first()

        if existing_user:
            print("An account with this email already exists.")
            return

        admin = User(
            name=name,
            email=email,
            password=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("Administrator account created successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

if __name__ == "__main__":
    create_admin()
