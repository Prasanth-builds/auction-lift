-- Resolve redeliveries before joining to the randomization ledger.
WITH ranked AS (
  SELECT *, ROW_NUMBER() OVER (
    PARTITION BY event_id ORDER BY received DESC
  ) AS version FROM events WHERE received <= :as_of
), activity AS (
  SELECT rider, SUM(kind='view') AS views, SUM(kind='click') AS clicks,
         MAX(kind='booking') AS booked
  FROM ranked WHERE version=1 AND day BETWEEN 0 AND 6
  GROUP BY rider
)
SELECT a.rider, a.arm, a.prior, COALESCE(b.views,0) AS views,
       COALESCE(b.clicks,0) AS clicks, COALESCE(b.booked,0) AS booked
FROM assignments a LEFT JOIN activity b USING(rider)
ORDER BY a.rider
