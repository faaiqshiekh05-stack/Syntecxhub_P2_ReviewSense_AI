import json
import os
from database import SessionLocal
from models import User, Review, SentimentResult

def migrate():
    db = SessionLocal()
    
    # 1. Get the ID of the user we created earlier
    admin_user = db.query(User).filter(User.email == "admin@reviewsense.ai").first()
    
    if not admin_user:
        print("❌ Error: No user found. Please run create_test_user.py first.")
        return

    # 2. Path to your JSON file
    json_path = os.path.join("data", "history_log.json")
    
    if not os.path.exists(json_path):
        print(f"❌ Error: {json_path} not found!")
        return

    with open(json_path, "r") as f:
        old_data = json.load(f)

    print(f"🔄 Starting migration of {len(old_data)} reviews...")

    for item in old_data:
        try:
            # 3. Insert into Reviews table
            new_review = Review(
                review_text=item.get("text"),
                user_id=admin_user.id,
                # We can't perfectly replicate the old timestamp if it's a string, 
                # but we'll use the current time by default.
            )
            db.add(new_review)
            db.flush() # This generates the ID for the next step

            # 4. Insert into SentimentResults table
            new_sentiment = SentimentResult(
                review_id=new_review.id,
                sentiment_label=item.get("sentiment"),
                polarity=float(item.get("polarity", 0)),
                confidence=float(item.get("confidence", 0)),
                model_used=item.get("model", "Legacy JSON")
            )
            db.add(new_sentiment)
            
        except Exception as e:
            print(f"⚠️ Skipping a row due to error: {e}")
            db.rollback()
            continue

    db.commit()
    db.close()
    print("✅ Migration complete! Your JSON history is now in MySQL.")

if __name__ == "__main__":
    migrate()