SELECT
    user_id,
    COUNT(*) AS buy_events,
    COUNT(DISTINCT event_date) AS purchase_days,
    COUNT(DISTINCT item_id) AS purchased_items,
    MIN(event_time) AS first_purchase_time,
    MAX(event_time) AS last_purchase_time
FROM user_behavior
WHERE behavior_type = 'buy'
GROUP BY user_id
ORDER BY buy_events DESC;