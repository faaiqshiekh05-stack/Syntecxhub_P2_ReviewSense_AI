from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from database import SessionLocal, engine, get_db
from scraper import scrape_reviews
import models
from pydantic import BaseModel
from textblob import TextBlob
import bcrypt

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="ReviewSense AI Backend")

# --- REQUEST MODELS ---
class ReviewRequest(BaseModel):
    text: str
    model_name: str
    category: str = "General"
    product_name: str = "General"

class ScrapeRequest(BaseModel):
    url: str
    max_pages: int = 3
    model_name: str = "TextBlob (Fast)"
    category: str = "General"

class BatchRequest(BaseModel):
    reviews: list[str]
    model_name: str
    filename: str = "manual_batch"
    category: str = "General"
    products: list[str] = []

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    contact_number: str = ""

class LoginRequest(BaseModel):
    email: str
    password: str

# --- SENTIMENT ANALYZER ---
class SentimentAnalyzer:
    def run_analysis(self, text, model_name):
        analysis = TextBlob(text)
        polarity = analysis.sentiment.polarity
        if polarity > 0.1:
            label = "Positive"
        elif polarity < -0.1:
            label = "Negative"
        else:
            label = "Neutral"
        return {
            "label":      label,
            "polarity":   round(polarity, 2),
            "confidence": round(abs(polarity), 2),
            "model":      model_name
        }

analyzer = SentimentAnalyzer()

# ----------------------------
# 🔐 AUTH ENDPOINTS
# ----------------------------
@app.post("/register")
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == request.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = bcrypt.hashpw(request.password.encode('utf-8'), bcrypt.gensalt())
    new_user = models.User(
        name=request.name,
        email=request.email,
        password_hash=hashed.decode('utf-8'),
        contact_number=request.contact_number
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "Registration successful", "user_id": new_user.id, "name": new_user.name}

@app.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == request.email).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not bcrypt.checkpw(request.password.encode('utf-8'), user.password_hash.encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"message": "Login successful", "user_id": user.id, "name": user.name, "email": user.email}

# ----------------------------
# 📊 DASHBOARD METRICS
# ----------------------------
@app.get("/dashboard/metrics")
def get_dashboard_metrics(batch_id: int = None, db: Session = Depends(get_db)):
    query = db.query(models.Review)
    if batch_id:
        query = query.filter(models.Review.batch_id == batch_id)

    total_reviews = query.count()
    review_ids    = [r.id for r in query.all()]

    sentiment_counts = db.query(
        models.SentimentResult.sentiment_label,
        func.count(models.SentimentResult.id)
    ).filter(
        models.SentimentResult.review_id.in_(review_ids)
    ).group_by(models.SentimentResult.sentiment_label).all()

    sentiment_dict = {"Positive": 0, "Negative": 0, "Neutral": 0}
    for label, count in sentiment_counts:
        if label in sentiment_dict:
            sentiment_dict[label] = count

    avg_polarity = db.query(
        func.avg(models.SentimentResult.polarity)
    ).filter(
        models.SentimentResult.review_id.in_(review_ids)
    ).scalar()
    avg_polarity = round(avg_polarity, 2) if avg_polarity else 0.0

    total_batches = db.query(func.count(models.Batch.id)).scalar()
    single_count  = db.query(func.count(models.Review.id)).filter(models.Review.batch_id == None).scalar()
    batch_count   = db.query(func.count(models.Review.id)).filter(models.Review.batch_id  != None).scalar()

    from datetime import datetime, timedelta
    daily_data = []
    for i in range(6, -1, -1):
        day = datetime.utcnow().date() - timedelta(days=i)
        day_query = db.query(func.count(models.Review.id)).filter(
            func.date(models.Review.created_at) == day
        )
        if batch_id:
            day_query = day_query.filter(models.Review.batch_id == batch_id)
        daily_data.append({"date": str(day), "count": day_query.scalar()})

    return {
        "total_reviews":       total_reviews,
        "total_batches":       total_batches,
        "avg_polarity":        avg_polarity,
        "sentiment_breakdown": sentiment_dict,
        "single_count":        single_count,
        "batch_count":         batch_count,
        "daily_data":          daily_data
    }

# ----------------------------
# 🔍 SINGLE ANALYZE
# ----------------------------
@app.post("/analyze")
def analyze_review(request: ReviewRequest, db: Session = Depends(get_db)):
    result  = analyzer.run_analysis(request.text, request.model_name)
    product = request.product_name.strip() if request.product_name.strip() else "General"

    new_review = models.Review(
        review_text=request.text,
        user_id=2,
        category=request.category,
        product_name=product
    )
    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    new_sentiment = models.SentimentResult(
        review_id=new_review.id,
        sentiment_label=result["label"],
        polarity=result["polarity"],
        confidence=result["confidence"],
        model_used=result["model"]
    )
    db.add(new_sentiment)
    db.commit()

    return {
        "sentiment":  result["label"],
        "polarity":   result["polarity"],
        "confidence": result["confidence"]
    }

# ----------------------------
# 📂 BATCH ANALYZE
# ----------------------------
@app.post("/batch")
def analyze_batch(request: BatchRequest, db: Session = Depends(get_db)):
    new_batch = models.Batch(
        user_id=2,
        filename=request.filename,
        category=request.category
    )
    db.add(new_batch)
    db.commit()
    db.refresh(new_batch)

    batch_results = []
    for idx, review_text in enumerate(request.reviews):
        result       = analyzer.run_analysis(review_text, request.model_name)
        product_name = request.products[idx] if request.products and idx < len(request.products) else "General"

        new_review = models.Review(
            review_text=review_text,
            user_id=2,
            batch_id=new_batch.id,
            category=request.category,
            product_name=product_name
        )
        db.add(new_review)
        db.commit()
        db.refresh(new_review)

        new_sentiment = models.SentimentResult(
            review_id=new_review.id,
            sentiment_label=result["label"],
            polarity=result["polarity"],
            confidence=result["confidence"],
            model_used=result["model"]
        )
        db.add(new_sentiment)
        db.commit()

        batch_results.append({
            "review":     review_text,
            "product":    product_name,
            "sentiment":  result["label"],
            "polarity":   result["polarity"],
            "confidence": result["confidence"]
        })

    return {"batch_id": new_batch.id, "results": batch_results}

# ----------------------------
# 📋 BATCH HISTORY
# ----------------------------
@app.get("/batches")
def get_all_batches(db: Session = Depends(get_db)):
    batches = db.query(models.Batch).order_by(models.Batch.id.desc()).all()
    result  = []
    for b in batches:
        count = db.query(func.count(models.Review.id)).filter(
            models.Review.batch_id == b.id
        ).scalar()

        sentiment_counts = db.query(
            models.SentimentResult.sentiment_label,
            func.count(models.SentimentResult.id)
        ).join(
            models.Review, models.Review.id == models.SentimentResult.review_id
        ).filter(
            models.Review.batch_id == b.id
        ).group_by(models.SentimentResult.sentiment_label).all()

        s_dict = {"Positive": 0, "Negative": 0, "Neutral": 0}
        for label, cnt in sentiment_counts:
            if label in s_dict:
                s_dict[label] = cnt

        result.append({
            "batch_id":            b.id,
            "filename":            b.filename,
            "category":            getattr(b, 'category', 'General'),
            "created_at":          b.created_at.strftime("%Y-%m-%d %H:%M") if b.created_at else "N/A",
            "review_count":        count,
            "sentiment_breakdown": s_dict
        })
    return result

@app.get("/batches/{batch_id}/reviews")
def get_batch_reviews(batch_id: int, db: Session = Depends(get_db)):
    reviews = db.query(models.Review).options(
        joinedload(models.Review.sentiment_results)
    ).filter(models.Review.batch_id == batch_id).all()

    result = []
    for r in reviews:
        s = r.sentiment_results[0] if r.sentiment_results else None
        result.append({
            "review":     r.review_text,
            "product":    r.product_name if r.product_name else "General",
            "category":   r.category if r.category else "General",
            "sentiment":  s.sentiment_label if s else "N/A",
            "polarity":   s.polarity        if s else 0.0,
            "confidence": s.confidence      if s else 0.0,
        })
    return result

@app.delete("/batches/{batch_id}")
def delete_batch(batch_id: int, db: Session = Depends(get_db)):
    try:
        reviews = db.query(models.Review).filter(models.Review.batch_id == batch_id).all()
        for r in reviews:
            db.query(models.SentimentResult).filter(models.SentimentResult.review_id == r.id).delete()
        db.query(models.Review).filter(models.Review.batch_id == batch_id).delete()
        db.query(models.Batch).filter(models.Batch.id == batch_id).delete()
        db.commit()
        return {"message": f"Batch #{batch_id} deleted successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

# ----------------------------
# 📜 HISTORY
# ----------------------------
@app.get("/history")
def get_history(db: Session = Depends(get_db)):
    results = db.query(models.Review).options(
        joinedload(models.Review.sentiment_results)
    ).all()

    history = []
    for r in results:
        s       = r.sentiment_results[0] if r.sentiment_results else None
        product = r.product_name if r.product_name and r.product_name.strip() else "General"
        history.append({
            "text":       r.review_text,
            "product":    product,
            "sentiment":  s.sentiment_label if s else "N/A",
            "polarity":   s.polarity        if s else 0.0,
            "confidence": s.confidence      if s else 0.0,
            "model":      s.model_used      if s else "Unknown",
            "timestamp":  r.created_at.strftime("%Y-%m-%d %H:%M:%S") if r.created_at else "N/A",
            "type":       "Batch" if r.batch_id else "Single",
            "category":   getattr(r, 'category', 'General')
        })
    return history[::-1]

@app.delete("/history/clear")
def clear_history(db: Session = Depends(get_db)):
    try:
        db.query(models.SentimentResult).delete()
        db.query(models.Review).delete()
        db.query(models.Batch).delete()
        db.commit()
        return {"message": "All history cleared successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.delete("/history/singles")
def clear_single_history(db: Session = Depends(get_db)):
    try:
        single_reviews = db.query(models.Review).filter(models.Review.batch_id == None).all()
        for r in single_reviews:
            db.query(models.SentimentResult).filter(models.SentimentResult.review_id == r.id).delete()
        db.query(models.Review).filter(models.Review.batch_id == None).delete()
        db.commit()
        return {"message": "Single analysis history cleared successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

# ----------------------------
# 🌐 SCRAPE AND ANALYZE
# ----------------------------
@app.post("/scrape-and-analyze")
def scrape_and_analyze(request: ScrapeRequest, db: Session = Depends(get_db)):
    print(f"[scrape_and_analyze] URL: {request.url} | Pages: {request.max_pages}")

    reviews, error, platform = scrape_reviews(request.url, request.max_pages)

    # ── Error from scraper ────────────────────────────────────────────
    if error:
        raise HTTPException(status_code=400, detail=error)

    # ── No reviews found (not an error, just empty) ───────────────────
    if not reviews:
        raise HTTPException(
            status_code=404,
            detail=(
                "No reviews found on this page. "
                "Possible reasons: (1) This product has no reviews yet. "
                "(2) The site loads reviews with JavaScript — paste the URL in your browser and check. "
                "(3) The site is temporarily blocking requests — try again in a few minutes."
            )
        )

    # ── Save batch ────────────────────────────────────────────────────
    filename  = f"{platform}_scrape_{len(reviews)}_reviews"
    new_batch = models.Batch(
        user_id=2,
        filename=filename,
        category=request.category
    )
    db.add(new_batch)
    db.commit()
    db.refresh(new_batch)

    # ── Analyze and save each review ──────────────────────────────────
    batch_results = []
    for rev in reviews:
        result = analyzer.run_analysis(rev['text'], request.model_name)

        new_review = models.Review(
            review_text=rev['text'],
            user_id=2,
            batch_id=new_batch.id,
            category=request.category,
            product_name=rev.get('product', 'General')
        )
        db.add(new_review)
        db.commit()
        db.refresh(new_review)

        new_sentiment = models.SentimentResult(
            review_id=new_review.id,
            sentiment_label=result["label"],
            polarity=result["polarity"],
            confidence=result["confidence"],
            model_used=result["model"]
        )
        db.add(new_sentiment)
        db.commit()

        batch_results.append({
            "review":     rev['text'],
            "product":    rev.get('product', 'General'),
            "sentiment":  result["label"],
            "polarity":   result["polarity"],
            "confidence": result["confidence"]
        })

    return {
        "batch_id": new_batch.id,
        "platform": platform,
        "total":    len(batch_results),
        "results":  batch_results
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)