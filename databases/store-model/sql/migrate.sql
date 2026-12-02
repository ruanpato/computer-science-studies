-- Copies the rows of the schema `original` to the schema `normalised`. Each part of a table that was split is a
-- projection of it: DISTINCT keeps one row for each model and one for each postal code.

INSERT INTO normalised.customer (customer_code, name, email, password, cpf)
SELECT customer_code, name, email, password, cpf
FROM original.customer;

INSERT INTO normalised.product_model (name, brand, description, weight, category)
SELECT DISTINCT name, brand, description, weight, category
FROM original.product;

INSERT INTO normalised.product (
    product_code, name, brand, color, stock, price, promotion, img_list, img_promo
)
SELECT product_code, name, brand, color, stock, price, promotion, img_list, img_promo
FROM original.product;

INSERT INTO normalised.place (postal_code, city, state)
SELECT DISTINCT postal_code, city, state
FROM original.address;

INSERT INTO normalised.address (address_id, postal_code, street, number)
SELECT address_id, postal_code, street, number
FROM original.address;

INSERT INTO normalised.purchase_order (
    order_id, delivery_date, purchase_date, final_value, customer_code, product_code, address_id
)
SELECT order_id, delivery_date, purchase_date, final_value, customer_code, product_code, address_id
FROM original.purchase_order;
