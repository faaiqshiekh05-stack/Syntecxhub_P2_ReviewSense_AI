from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float, DateTime
from sqlalchemy.orm import relationship
import datetime
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    contact_number = Column(String(20))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    reviews = relationship("Review", backref="user")
    batches = relationship("Batch", backref="user")

class Batch(Base):
    __tablename__ = "batches"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)  # FIXED: was uploaded_at
    user_id = Column(Integer, ForeignKey("users.id"))
    category = Column(String(100), default="General")
    reviews = relationship("Review", backref="batch")

class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True, index=True)
    review_text = Column(Text, nullable=False)
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    category = Column(String(100), default="General")
    product_name = Column(String(100), default="General")  # ✅ Must be here
    sentiment_results = relationship("SentimentResult", backref="review")

class SentimentResult(Base):
    __tablename__ = "sentiment_results"
    id = Column(Integer, primary_key=True, index=True)
    review_id = Column(Integer, ForeignKey("reviews.id"), unique=True)
    sentiment_label = Column(String(20))
    polarity = Column(Float)
    confidence = Column(Float)
    model_used = Column(String(50))