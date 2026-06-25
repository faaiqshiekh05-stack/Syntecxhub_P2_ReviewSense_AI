USE review_sense_ai_db;

-- 1. See all registered users
SELECT id, name, email, contact_number, created_at
FROM users;

-- 2. See all reviews with sentiment
SELECT 
    r.id,
    r.review_text,
    r.created_at,
    s.sentiment_label,
    s.polarity,
    s.confidence,
    s.model_used,
    CASE WHEN r.batch_id IS NULL THEN 'Single' ELSE 'Batch' END AS type
FROM reviews r
LEFT JOIN sentiment_results s ON r.id = s.review_id
ORDER BY r.created_at DESC;

-- 3. See only single analysis history
SELECT 
    r.review_text,
    s.sentiment_label,
    s.polarity,
    s.confidence,
    s.model_used,
    r.created_at
FROM reviews r
LEFT JOIN sentiment_results s ON r.id = s.review_id
WHERE r.batch_id IS NULL
ORDER BY r.created_at DESC;

-- 4. See only batch history
SELECT 
    b.id AS batch_id,
    b.filename,
    r.review_text,
    s.sentiment_label,
    s.polarity,
    s.confidence,
    r.created_at
FROM batches b
JOIN reviews r ON b.id = r.batch_id
LEFT JOIN sentiment_results s ON r.id = s.review_id
ORDER BY b.id DESC, r.created_at DESC;

-- 5. Sentiment count summary
SELECT sentiment_label, COUNT(*) AS total
FROM sentiment_results
GROUP BY sentiment_label;

-- 6. Total reviews count
SELECT COUNT(*) AS total_reviews FROM reviews;

-- 7. Clear all history
DELETE FROM sentiment_results;
DELETE FROM reviews;
DELETE FROM batches;