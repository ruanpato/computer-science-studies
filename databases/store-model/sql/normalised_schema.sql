-- The tables of store-schema/create_schema.sql, decomposed until each one is in BCNF under the dependencies of
-- dependencies.toml. Every candidate key is declared, so PostgreSQL enforces the dependencies that are left
-- inside one table. The types are the ones of the original schema.

CREATE TABLE customer (
    customer_code SERIAL CONSTRAINT pk_customer PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    email VARCHAR(30) NOT NULL CONSTRAINT uq_customer_email UNIQUE,
    password VARCHAR(30) NOT NULL,
    cpf BIGINT NOT NULL CONSTRAINT uq_customer_cpf UNIQUE
);

CREATE TABLE product_model (
    name VARCHAR(100) NOT NULL,
    brand VARCHAR(20) NOT NULL,
    description VARCHAR(400) NOT NULL,
    weight VARCHAR(10) NOT NULL,
    category VARCHAR(15) NOT NULL,
    CONSTRAINT pk_product_model PRIMARY KEY (name, brand)
);

CREATE TABLE product (
    product_code INTEGER CONSTRAINT pk_product PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    brand VARCHAR(20) NOT NULL,
    color VARCHAR(15) NOT NULL,
    stock INTEGER NOT NULL,
    price REAL NOT NULL,
    promotion CHAR(1) NOT NULL,
    img_list VARCHAR(40) NOT NULL,
    img_promo VARCHAR(40) NOT NULL,
    CONSTRAINT uq_product_color UNIQUE (name, brand, color),
    CONSTRAINT fk_product_model FOREIGN KEY (name, brand) REFERENCES product_model (name, brand)
);

CREATE TABLE place (
    postal_code INTEGER CONSTRAINT pk_place PRIMARY KEY,
    city VARCHAR(20) NOT NULL,
    state VARCHAR(20) NOT NULL
);

CREATE TABLE address (
    address_id SERIAL CONSTRAINT pk_address PRIMARY KEY,
    postal_code INTEGER NOT NULL,
    street VARCHAR(50) NOT NULL,
    number VARCHAR(5) NOT NULL,
    CONSTRAINT uq_address UNIQUE (postal_code, street, number),
    CONSTRAINT fk_address_place FOREIGN KEY (postal_code) REFERENCES place (postal_code)
);

CREATE TABLE purchase_order (
    order_id SERIAL CONSTRAINT pk_purchase_order PRIMARY KEY,
    delivery_date DATE NOT NULL,
    purchase_date DATE NOT NULL,
    final_value REAL NOT NULL,
    customer_code INTEGER NOT NULL,
    product_code INTEGER NOT NULL,
    address_id INTEGER NOT NULL,
    CONSTRAINT fk_purchase_order_customer FOREIGN KEY (customer_code) REFERENCES customer (customer_code),
    CONSTRAINT fk_purchase_order_product FOREIGN KEY (product_code) REFERENCES product (product_code),
    CONSTRAINT fk_address FOREIGN KEY (address_id) REFERENCES address (address_id)
);
