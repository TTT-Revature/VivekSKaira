SELECT order_id, ordered_at, delivered_at, TIMESTAMPDIFF(MINUTE, ordered_at, delivered_at) AS delivery_in_minutes FROM food_orders;

SELECT r.name AS restaurant_name, COUNT(f.order_id) AS total_orders, AVG(f.rating) AS average_rating FROM restaurants r INNER JOIN food_orders f ON r.restaurant_id = f.restaurant_id
GROUP BY r.restaurant_id, r.name HAVING AVG(f.rating) >= 4 AND COUNT(f.order_id) > 1;

SELECT HOUR(ordered_at) AS order_hour, COUNT(*) AS total_orders, SUM(amount) AS total_revenue FROM food_orders
GROUP BY HOUR(ordered_at) ORDER BY total_orders DESC, total_revenue DESC;