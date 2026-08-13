WITH first_view AS (
    SELECT
        user_id,
        category_id,
        MIN(event_time) AS first_view_time
    FROM user_behavior
    WHERE behavior_type = 'pv'
    GROUP BY
        user_id,
        category_id
),

first_intent AS (
    SELECT
        v.user_id,
        v.category_id,
        MIN(b.event_time) AS first_intent_time
    FROM first_view AS v
    INNER JOIN user_behavior AS b
        ON v.user_id = b.user_id
       AND v.category_id = b.category_id
    WHERE b.behavior_type IN ('fav', 'cart')
      AND b.event_time >= v.first_view_time
    GROUP BY
        v.user_id,
        v.category_id
),

first_purchase AS (
    SELECT
        i.user_id,
        i.category_id,
        MIN(b.event_time) AS first_purchase_time
    FROM first_intent AS i
    INNER JOIN user_behavior AS b
        ON i.user_id = b.user_id
       AND i.category_id = b.category_id
    WHERE b.behavior_type = 'buy'
      AND b.event_time >= i.first_intent_time
    GROUP BY
        i.user_id,
        i.category_id
),

category_counts AS (
    SELECT
        v.category_id,
        COUNT(*) AS view_users,
        COUNT(i.user_id) AS intent_users,
        COUNT(p.user_id) AS purchase_users
    FROM first_view AS v
    LEFT JOIN first_intent AS i
        ON v.user_id = i.user_id
       AND v.category_id = i.category_id
    LEFT JOIN first_purchase AS p
        ON v.user_id = p.user_id
       AND v.category_id = p.category_id
    GROUP BY v.category_id
)

SELECT
    category_id,
    view_users,
    intent_users,
    purchase_users,

    ROUND(
        100.0 * intent_users
        / NULLIF(view_users, 0),
        2
    ) AS view_to_intent_rate,

    ROUND(
        100.0 * purchase_users
        / NULLIF(intent_users, 0),
        2
    ) AS intent_to_purchase_rate,

    ROUND(
        100.0 * purchase_users
        / NULLIF(view_users, 0),
        2
    ) AS overall_conversion_rate
FROM category_counts
ORDER BY purchase_users DESC;