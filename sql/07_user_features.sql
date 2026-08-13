WITH user_metrics AS (
    SELECT
        user_id,
        COUNT(*) AS total_events,

        SUM(CASE
            WHEN behavior_type = 'pv' THEN 1 ELSE 0
        END) AS pv_events,

        SUM(CASE
            WHEN behavior_type = 'fav' THEN 1 ELSE 0
        END) AS fav_events,

        SUM(CASE
            WHEN behavior_type = 'cart' THEN 1 ELSE 0
        END) AS cart_events,

        SUM(CASE
            WHEN behavior_type = 'buy' THEN 1 ELSE 0
        END) AS buy_events,

        COUNT(DISTINCT event_date) AS active_days,

        COUNT(DISTINCT CASE
            WHEN behavior_type = 'buy'
            THEN event_date
        END) AS purchase_days,

        COUNT(DISTINCT CASE
            WHEN behavior_type = 'buy'
            THEN item_id
        END) AS purchased_items,

        MAX(event_time) AS last_active_time,

        MAX(CASE
            WHEN behavior_type = 'buy'
            THEN event_time
        END) AS last_purchase_time

    FROM user_behavior
    GROUP BY user_id
)

SELECT
    *,
    fav_events + cart_events AS intent_events,

    ROUND(
        julianday('2017-12-04 00:00:00')
        - julianday(last_active_time),
        2
    ) AS active_recency_days,

    ROUND(
        julianday('2017-12-04 00:00:00')
        - julianday(last_purchase_time),
        2
    ) AS purchase_recency_days

FROM user_metrics
ORDER BY user_id;