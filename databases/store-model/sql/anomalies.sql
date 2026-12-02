-- Variants of the orders that break the normal forms, and what goes wrong in them. The statements run one after
-- the other, after the schemas `original` and `normalised` have their rows. A line with "fails:" names the error
-- that the statement above it must give.

-- # 1NF: a list inside a column
-- To put several products in an order, this variant writes their codes in a text.

CREATE TABLE variants.list_order (
    order_id INTEGER PRIMARY KEY,
    customer_code INTEGER NOT NULL,
    product_codes VARCHAR(40) NOT NULL
);

INSERT INTO variants.list_order (order_id, customer_code, product_codes) VALUES
    (1, 1, '11, 31'),
    (2, 5, '21'),
    (3, 2, '12, 112');

-- Who ordered the product 11? A search in the text also finds the order with the product 112.

SELECT order_id, product_codes
FROM variants.list_order
WHERE product_codes LIKE '%11%'
ORDER BY order_id;

-- A foreign key cannot look inside the text either, and nobody sells the product 112 or the product 9999.

INSERT INTO variants.list_order (order_id, customer_code, product_codes) VALUES (4, 4, '11, 9999');

-- One row for each product of an order is in 1NF, and both problems are gone. This table is what a relationship
-- between many orders and many products becomes.

CREATE TABLE variants.order_item (
    order_id INTEGER NOT NULL,
    product_code INTEGER NOT NULL REFERENCES original.product (product_code),
    PRIMARY KEY (order_id, product_code)
);

INSERT INTO variants.order_item (order_id, product_code) VALUES (1, 11), (1, 31), (2, 21);

SELECT order_id
FROM variants.order_item
WHERE product_code = 11;

INSERT INTO variants.order_item (order_id, product_code) VALUES (4, 9999);
-- fails: foreign_key_violation

-- # Update anomaly in the original tables
-- The umbrella comes in two colours, and each one is a row of product with the description of the model in it. A new
-- description reaches one of them.

UPDATE original.product
SET description = 'Keeps the rain out, mostly'
WHERE product_code = 11;

SELECT brand, name, COUNT(DISTINCT description) AS descriptions
FROM original.product
GROUP BY brand, name
HAVING COUNT(DISTINCT description) > 1;

UPDATE normalised.product_model
SET description = 'Keeps the rain out, mostly'
WHERE brand = 'Nimbus & Sons' AND name = 'Drizzle Denier';

SELECT p.product_code, p.color, m.description
FROM normalised.product p
JOIN normalised.product_model m USING (name, brand)
WHERE p.brand = 'Nimbus & Sons'
ORDER BY p.product_code;

-- # Everything in one table
-- The orders with the data of their customer and their address, so that no query needs a join. The key is still
-- order_id, and it determines the name of the customer only through customer_code: not in 3NF.

CREATE TABLE variants.flat_order AS
SELECT o.order_id, o.purchase_date, o.product_code, o.final_value, o.customer_code, c.name, c.email,
    a.street, a.number, a.postal_code, a.city
FROM original.purchase_order o
JOIN original.customer c USING (customer_code)
JOIN original.address a USING (address_id);

ALTER TABLE variants.flat_order ADD PRIMARY KEY (order_id);

SELECT order_id, customer_code, name, email, city
FROM variants.flat_order
ORDER BY order_id;

-- # Update anomaly
-- Saci has a new e-mail, and the program changes it in the order that is on the screen.

UPDATE variants.flat_order
SET email = 'saci@dust-devil'
WHERE order_id = 2;

SELECT customer_code, COUNT(DISTINCT email) AS emails
FROM variants.flat_order
GROUP BY customer_code
HAVING COUNT(DISTINCT email) > 1;

-- In the table of customers the e-mail is in one row, and there is no other to forget.

UPDATE normalised.customer
SET email = 'saci@dust-devil'
WHERE customer_code = 5;

SELECT o.order_id, c.email
FROM normalised.purchase_order o
JOIN normalised.customer c USING (customer_code)
WHERE customer_code = 5
ORDER BY o.order_id;

-- # Insertion anomaly
-- Cuca signs up and has not ordered anything. The table has no place for a customer without an order.

INSERT INTO variants.flat_order (customer_code, name, email) VALUES (6, 'Cuca Cauldron', 'cuca@swamp');
-- fails: not_null_violation

INSERT INTO normalised.customer (customer_code, name, email, password, cpf)
VALUES (6, 'Cuca Cauldron', 'cuca@swamp', 'sleep tight', 606);

-- # Deletion anomaly
-- Boto cancels an order, the only one, and the store forgets who Boto is.

DELETE FROM variants.flat_order
WHERE order_id = 6;

SELECT COUNT(*) AS rows_about_boto
FROM variants.flat_order
WHERE name = 'Boto Moonlight';

DELETE FROM normalised.purchase_order
WHERE order_id = 6;

SELECT customer_code, name
FROM normalised.customer
WHERE name = 'Boto Moonlight';

-- # The price of BCNF
-- The address was split in two, and the dependency {street, number, city, state} -> {postal_code} is now across
-- both tables. No key of theirs refuses a second postal code for the same building.

INSERT INTO normalised.place (postal_code, city, state) VALUES (1001, 'Port Yesterday', 'Upper Nowhere');

INSERT INTO normalised.address (address_id, postal_code, street, number)
VALUES (7, 1001, 'Endless Queue Avenue', '1');

SELECT a.street, a.number, p.city, p.state, COUNT(*) AS postal_codes
FROM normalised.address a
JOIN normalised.place p USING (postal_code)
GROUP BY a.street, a.number, p.city, p.state
HAVING COUNT(*) > 1;
