WITH first_view AS (
    SELECT
        user_id,
        MIN(event_time) AS first_view_time
    FROM user_behavior
    WHERE behavior_type = 'pv'
    GROUP BY user_id
),

first_intent AS (
    SELECT
        b.user_id,
        MIN(b.event_time) AS first_intent_time
    FROM user_behavior AS b
    INNER JOIN first_view AS v
        ON b.user_id = v.user_id
    WHERE b.behavior_type IN ('fav', 'cart')
      AND b.event_time >= v.first_view_time
    GROUP BY b.user_id
),

first_purchase AS (
    SELECT
        b.user_id,
        MIN(b.event_time) AS first_purchase_time
    FROM user_behavior AS b
    INNER JOIN first_intent AS i
        ON b.user_id = i.user_id
    WHERE b.behavior_type = 'buy'
      AND b.event_time >= i.first_intent_time
    GROUP BY b.user_id
),

funnel_counts AS (
    SELECT
        (SELECT COUNT(*) FROM first_view) AS view_users,
        (SELECT COUNT(*) FROM first_intent) AS intent_users,
        (SELECT COUNT(*) FROM first_purchase) AS purchase_users
)

SELECT
    view_users,
    intent_users,
    purchase_users,

    ROUND(
        100.0 * intent_users / NULLIF(view_users, 0),
        2
    ) AS view_to_intent_rate,

    ROUND(
        100.0 * purchase_users / NULLIF(intent_users, 0),
        2
    ) AS intent_to_purchase_rate,

    ROUND(
        100.0 * purchase_users / NULLIF(view_users, 0),
        2
    ) AS overall_conversion_rate
FROM funnel_counts;