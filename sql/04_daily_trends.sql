WITH daily_metrics AS (
    SELECT
        event_date,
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
            WHEN behavior_type = 'pv'
            THEN user_id
        END) AS pv_users,

        COUNT(DISTINCT CASE
            WHEN behavior_type = 'buy'
            THEN user_id
        END) AS buy_users
    FROM user_behavior
    GROUP BY event_date
)

SELECT
    *,
    ROUND(
        100.0 * buy_users / NULLIF(pv_users, 0),
        2
    ) AS daily_buy_user_rate,

    ROUND(
        1000.0 * buy_events / NULLIF(pv_events, 0),
        2
    ) AS buys_per_1000_pv
FROM daily_metrics
ORDER BY event_date;