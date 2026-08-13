WITH RECURSIVE day_numbers(day_number) AS (
    SELECT 0

    UNION ALL

    SELECT day_number + 1
    FROM day_numbers
    WHERE day_number < 8
),

first_activity AS (
    SELECT
        user_id,
        MIN(event_date) AS cohort_date
    FROM user_behavior
    GROUP BY user_id
),

cohort_sizes AS (
    SELECT
        cohort_date,
        COUNT(*) AS cohort_size
    FROM first_activity
    GROUP BY cohort_date
),

daily_activity AS (
    SELECT DISTINCT
        user_id,
        event_date
    FROM user_behavior
),

retained AS (
    SELECT
        f.cohort_date,

        CAST(
            julianday(a.event_date)
            - julianday(f.cohort_date)
            AS INTEGER
        ) AS day_number,

        COUNT(DISTINCT f.user_id) AS retained_users

    FROM first_activity AS f

    INNER JOIN daily_activity AS a
        ON f.user_id = a.user_id
       AND a.event_date >= f.cohort_date

    GROUP BY
        f.cohort_date,
        day_number
),

cohort_grid AS (
    SELECT
        c.cohort_date,
        c.cohort_size,
        d.day_number
    FROM cohort_sizes AS c
    CROSS JOIN day_numbers AS d
    WHERE d.day_number <= CAST(
        julianday('2017-12-03')
        - julianday(c.cohort_date)
        AS INTEGER
    )
)

SELECT
    g.cohort_date,
    g.cohort_size,
    g.day_number,
    COALESCE(r.retained_users, 0) AS retained_users,

    ROUND(
        100.0 * COALESCE(r.retained_users, 0)
        / NULLIF(g.cohort_size, 0),
        2
    ) AS retention_rate

FROM cohort_grid AS g

LEFT JOIN retained AS r
    ON g.cohort_date = r.cohort_date
   AND g.day_number = r.day_number

ORDER BY
    g.cohort_date,
    g.day_number;