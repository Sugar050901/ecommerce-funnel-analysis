SELECT
    behavior_type,
    COUNT(*) AS event_count,
    COUNT(DISTINCT user_id) AS user_count,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
        2
    ) AS event_percentage
FROM user_behavior
GROUP BY behavior_type
ORDER BY event_count DESC;