SELECT
  CASE WHEN user_type = 'sme' THEN 'business' ELSE 'individual' END
    || CASE WHEN (last_bike_order_date IS NOT NULL)::INT
               + (last_bulky_order_date IS NOT NULL)::INT
               + (last_truck_order_date IS NOT NULL)::INT > 1
            THEN ', several services' ELSE ', one service' END AS persona,
  COUNT(*)                                                     AS customers,
  ROUND(AVG(order_count_30d), 1)                               AS orders_30d
FROM user_profile
WHERE first_order_date IS NOT NULL
GROUP BY persona
ORDER BY persona
