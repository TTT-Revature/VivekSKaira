CREATE DATABASE food_delivery;
USE food_delivery;

CREATE TABLE restaurants (
    restaurant_id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    cuisine VARCHAR(50),
    area VARCHAR(50)
);

CREATE TABLE delivery_agents (
    agent_id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    vehicle VARCHAR(50)
);

CREATE TABLE food_orders (
    order_id INT PRIMARY KEY,
    restaurant_id INT,
    agent_id INT,
    amount DECIMAL(10,2) NOT NULL CHECK (amount > 0),
    ordered_at DATETIME NOT NULL,
    delivered_at DATETIME,
    rating INT CHECK (rating BETWEEN 1 AND 5 OR rating IS NULL),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id),
    FOREIGN KEY (agent_id) REFERENCES delivery_agents(agent_id),
    CHECK (delivered_at IS NULL OR delivered_at > ordered_at)
);

INSERT INTO restaurants VALUES
(1, 'Annapoorna', 'South Indian', 'Anna Nagar'),
(2, 'Biryani Hub', 'Mughlai', 'T Nagar'),
(3, 'Green Bowl', 'Salads', 'Adyar'),
(4, 'Pizza Point', 'Italian', 'Velachery');

INSERT INTO delivery_agents VALUES
(1, 'Raju', 'BIKE'),
(2, 'Sundar', 'BIKE'),
(3, 'Pooja', 'EV-SCOOTER'),
(4, 'Manoj', 'BIKE');

INSERT INTO food_orders VALUES
(1, 1, 1, 320, '2026-12-10 12:05', '2026-12-10 12:40', 5),
(2, 2, 2, 540, '2026-12-10 12:30', '2026-12-10 13:25', 3),
(3, 1, 2, 610, '2026-12-10 13:10', '2026-12-10 13:50', 4),
(4, 3, 3, 280, '2026-12-10 19:45', '2026-12-10 20:15', 5),
(5, 2, 2, 720, '2026-12-10 20:05', '2026-12-10 21:15', 2),
(6, 1, 3, 250, '2026-12-11 08:15', '2026-12-11 08:45', 4),
(7, 2, 1, 480, '2026-12-11 20:20', '2026-12-11 20:58', 4),
(8, 4, NULL, 450, '2026-12-11 21:00', NULL, NULL);