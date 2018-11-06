CREATE TABLE EMPREGADO( id int not null primary key, nome varchar, cpf CHAR(12) NOT NULL, Num_Departamento SMALLINT NOT NULL, Salario DECIMAL(10,2), Supervisor CHAR(12) );
INSERT INTO EMPREGADO VALUES(1, 'Arlindo', '12345678', 1, 1500, 'God');
INSERT INTO EMPREGADO VALUES(2, 'Bianca', '12344321', 0, 2500, 'God');
INSERT INTO EMPREGADO VALUES(3, 'César', '87654321', 0, 3500, 'God');
INSERT INTO EMPREGADO VALUES(4, 'Daiana', '01010101', 0, 5500, 'God');
INSERT INTO EMPREGADO VALUES(5, 'Euclides', '10101010', 1, 2000, 'God');
INSERT INTO EMPREGADO VALUES(6, 'Fátima', '12344321', 0, 2500, 'God');
INSERT INTO EMPREGADO VALUES(7, 'Gêngis Khan', '11621227', 6500, 3500, 'God');
INSERT INTO EMPREGADO VALUES(8, 'Helen', '99999999', 1, 7500, 'God');

CREATE TABLE Auditoria(
	empregado_ID int, 
	cpf CHAR(12) NOT NULL, 
	Num_Departamento SMALLINT NOT NULL, 
	Salario DECIMAL(10,2 ), 
	Supervisor CHAR(12), 
	evento int, 
	usuario varchar, 
	date date
);