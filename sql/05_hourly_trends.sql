WITH hourly_metrics AS (
    SELECT
        event_hour,
        COUNT(*) AS total_events,
        COUNT(DISTINCT user_id) AS active_users,

        SUM(
            CASE WHEN behavior_type = 'pv'
            THEN 1 ELSE 0 END
        ) AS pv_events,

        SUM(
            CASE WHEN behavior_type = 'fav'
            THEN 1 ELSE 0 END
        ) AS fav_events,

        SUM(
            CASE WHEN behavior_type = 'cart'
            THEN 1 ELSE 0 END
        ) AS cart_events,

        SUM(
            CASE WHEN behavior_type = 'buy'
            THEN 1 ELSE 0 END
        ) AS buy_events,

        COUNT(DISTINCT CASE
            WHEN behavior_type = 'buy'
            THEN user_id
        END) AS buy_users
    FROM user_behavior
    GROUP BY event_hour
)

SELECT
    *,
    ROUND(
        1000.0 * buy_events / NULLIF(pv_events, 0),
        2
    ) AS buys_per_1000_pv
FROM hourly_metrics
ORDER BY event_hour;