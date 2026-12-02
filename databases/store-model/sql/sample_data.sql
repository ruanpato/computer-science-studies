-- Sample rows for the tables of store-schema/create_schema.sql. The people, the places and the products are
-- invented. Every dependency that dependencies.toml claims holds in these rows, and each one that it rejects
-- is contradicted by two of them.

INSERT INTO customer (customer_code, name, email, password, cpf) VALUES
    (1, 'Iara Tidewell', 'iara@lagoon', 'swordfish', 101),
    (2, 'Boto Moonlight', 'boto@party', 'white hat', 202),
    (3, 'Iara Tidewell', 'the-other-iara@lagoon', 'i was here first', 303),
    (4, 'Curupira Backfoot', 'curupira@forest', 'swordfish', 404),
    (5, 'Saci Onelegge', 'saci@whirlwind', 'left shoes only', 505);

INSERT INTO product (
    product_code, name, description, color, stock, weight, category, price, brand, promotion,
    img_list, img_promo
) VALUES
    (11, 'Drizzle Denier', 'Keeps the rain out and the in-laws in', 'black', 40, '450 g', 'umbrella',
        39.5, 'Nimbus & Sons', 'N', 'denier-black.txt', 'denier-black-big.txt'),
    (12, 'Drizzle Denier', 'Keeps the rain out and the in-laws in', 'yellow', 3, '450 g', 'umbrella',
        44.5, 'Nimbus & Sons', 'N', 'denier-yellow.txt', 'denier-yellow-big.txt'),
    (13, 'Drizzle Denier', 'An homage, says the lawyer', 'black', 900, '300 g', 'umbrella',
        9.5, 'Puddle Inc', 'Y', 'homage.txt', 'homage-big.txt'),
    (21, 'Left Sock', 'The right one is sold separately', 'grey', 70, '40 g', 'clothing',
        12, 'Solemate', 'N', 'sock.txt', 'sock-big.txt'),
    (22, 'Right Sock', 'The left one is sold separately', 'grey', 0, '40 g', 'clothing',
        12, 'Solemate', 'N', 'sock.txt', 'sock-big.txt'),
    (31, 'Homework Eater', 'A robot dog with an excuse ready', 'chrome', 5, '3 kg', 'pet',
        250, 'Solemate', 'Y', 'dog.txt', 'dog-big.txt');

INSERT INTO address (address_id, postal_code, street, number, city, state) VALUES
    (1, 1000, 'Endless Queue Avenue', '1', 'Port Yesterday', 'Upper Nowhere'),
    (2, 1500, 'Endless Queue Avenue', '9000', 'Port Yesterday', 'Upper Nowhere'),
    (3, 2000, 'Only Street', '7', 'Mudville', 'Upper Nowhere'),
    (4, 2000, 'The Other Street', '7', 'Mudville', 'Upper Nowhere'),
    (5, 3000, 'Only Street', '7', 'Mudville', 'Lower Nowhere'),
    (6, 2000, 'Only Street', '8B', 'Mudville', 'Upper Nowhere');

INSERT INTO purchase_order (
    order_id, purchase_date, delivery_date, final_value, customer_code, product_code, address_id
) VALUES
    (1, '2017-11-20', '2017-11-24', 39.5, 1, 11, 1),
    (2, '2017-11-20', '2017-12-01', 12, 5, 21, 3),
    (3, '2017-11-24', '2017-12-01', 6, 5, 21, 3),
    (4, '2017-11-24', '2017-12-01', 6, 5, 21, 3),
    (5, '2017-12-02', '2017-12-22', 250, 1, 31, 4),
    (6, '2017-12-02', '2017-12-05', 44.5, 2, 12, 2),
    (7, '2017-12-11', '2017-12-13', 9.5, 4, 13, 5);
