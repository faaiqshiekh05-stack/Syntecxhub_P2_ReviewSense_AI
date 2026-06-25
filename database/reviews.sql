USE review_sense_ai_db;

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