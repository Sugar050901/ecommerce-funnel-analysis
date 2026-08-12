SELECT
    COUNT(*) AS total_events,
    COUNT(DISTINCT user_id) AS total_users,
    COUNT(DISTINCT item_id) AS total_items,
    COUNT(DISTINCT category_id) AS total_categories,
    COUNT(DISTINCT event_date) AS active_days,

    SUM(CASE
        WHEN behavior_type = 'pv' THEN 1
        ELSE 0
    END) AS pv_events,

    COUNT(DISTINCT CASE
        WHEN behavior_type = 'buy' THEN user_id
    END) AS purchasing_users,

    ROUND(
        1.0 * SUM(
            CASE WHEN behavior_type = 'pv' THEN 1 ELSE 0 END
        ) / COUNT(DISTINCT user_id),
        2
    ) AS pv_per_user
FROM user_behavior;