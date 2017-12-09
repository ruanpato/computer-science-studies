CREATE DATABASE iMarket2017;

CREATE TABLE cliente(
	codc SERIAL CONSTRAINT pk_cliente PRIMARY KEY,
	nome VARCHAR(50) NOT NULL ,
	email VARCHAR (30) NOT NULL,
	senha VARCHAR(30) NOT NULL,
	cpf BIGINT NOT NULL
);

CREATE TABLE produto(
    codp INTEGER CONSTRAINT pk_produto PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    descricao VARCHAR(400) NOT NULL,
    cor VARCHAR(15) NOT NULL,
    estoque INTEGER NOT NULL,
    peso VARCHAR(10) NOT NULL,
    categoria VARCHAR(15) NOT NULL,
    preco REAL NOT NULL,
    marca VARCHAR(20) NOT NULL,
    promocao CHAR(1) NOT NULL,
    img_list VARCHAR(40) NOT NULL,
    img_promo VARCHAR(40) NOT NULL
);

CREATE TABLE pedido(
	id_pedido SERIAL CONSTRAINT pk_pedido PRIMARY KEY,
	data_entrega DATE NOT NULL,
	data_compra DATE NOT NULL,
	valor_final REAL NOT NULL,
	codc INTEGER NOT NULL,
	CONSTRAINT fk_pedido_cliente FOREIGN KEY(codc) REFERENCES cliente(codc),
	codp INTEGER NOT NULL,
	CONSTRAINT fk_pedido_produto FOREIGN KEY(codp) REFERENCES produto(codp),
	id_ender INTEGER NOT NULL,
	CONSTRAINT fk_endereco FOREIGN KEY(id_ender) REFERENCES endereco(id_ender)
);

CREATE TABLE endereco(
	id_ender SERIAL CONSTRAINT pk_endereco PRIMARY KEY,
	cep INTEGER NOT NULL,
	rua VARCHAR(50) NOT NULL,
	numero VARCHAR(5) NOT NULL,
	cidade VARCHAR(20) NOT NULL,
	estado VARCHAR(20) NOT NULL
);
