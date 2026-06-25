from database import SessionLocal
from models import User
from auth import get_password_hash

def create_user():
    db = SessionLocal()
    
    # 1. Double check if user exists
    email_to_use = "admin@reviewsense.ai"
    existing_user = db.query(User).filter(User.email == email_to_use).first()
    
    if existing_user:
        print(f"✅ User {email_to_use} already exists in MySQL!")
        db.close()
        return

    # 2. Use a short, simple password string
    raw_password = "AdminPassword123" 

    try:
        # 3. Create the user object
        new_user = User(
            name="Admin User",
            email=email_to_use,
            # We explicitly slice [:72] just in case of any weird encoding
            password_hash=get_password_hash(raw_password[:72]),
            contact_number="123-456-7890"
        )
        
        db.add(new_user)
        db.commit()
        print(f"✅ User created successfully with ID: {new_user.id}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_user()