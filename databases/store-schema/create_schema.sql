CREATE DATABASE iMarket2017;

CREATE TABLE customer (
    customer_code SERIAL CONSTRAINT pk_customer PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    email VARCHAR(30) NOT NULL,
    password VARCHAR(30) NOT NULL,
    cpf BIGINT NOT NULL
);

CREATE TABLE product (
    product_code INTEGER CONSTRAINT pk_product PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description VARCHAR(400) NOT NULL,
    color VARCHAR(15) NOT NULL,
    stock INTEGER NOT NULL,
    weight VARCHAR(10) NOT NULL,
    category VARCHAR(15) NOT NULL,
    price REAL NOT NULL,
    brand VARCHAR(20) NOT NULL,
    promotion CHAR(1) NOT NULL,
    img_list VARCHAR(40) NOT NULL,
    img_promo VARCHAR(40) NOT NULL
);

CREATE TABLE address (
    address_id SERIAL CONSTRAINT pk_address PRIMARY KEY,
    postal_code INTEGER NOT NULL,
    street VARCHAR(50) NOT NULL,
    number VARCHAR(5) NOT NULL,
    city VARCHAR(20) NOT NULL,
    state VARCHAR(20) NOT NULL
);

CREATE TABLE purchase_order (
    order_id SERIAL CONSTRAINT pk_purchase_order PRIMARY KEY,
    delivery_date DATE NOT NULL,
    purchase_date DATE NOT NULL,
    final_value REAL NOT NULL,
    customer_code INTEGER NOT NULL,
    CONSTRAINT fk_purchase_order_customer FOREIGN KEY (customer_code) REFERENCES customer (customer_code),
    product_code INTEGER NOT NULL,
    CONSTRAINT fk_purchase_order_product FOREIGN KEY (product_code) REFERENCES product (product_code),
    address_id INTEGER NOT NULL,
    CONSTRAINT fk_address FOREIGN KEY (address_id) REFERENCES address (address_id)
);
