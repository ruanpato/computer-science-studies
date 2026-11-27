CREATE TABLE employee (
    id INT NOT NULL PRIMARY KEY,
    name VARCHAR,
    cpf CHAR(12) NOT NULL,
    department_number SMALLINT NOT NULL,
    salary DECIMAL(10, 2),
    supervisor CHAR(12)
);

INSERT INTO employee VALUES (1, 'Arlindo', '12345678', 1, 1500, 'God');
INSERT INTO employee VALUES (2, 'Bianca', '12344321', 0, 2500, 'God');
INSERT INTO employee VALUES (3, 'César', '87654321', 0, 3500, 'God');
INSERT INTO employee VALUES (4, 'Daiana', '01010101', 0, 5500, 'God');
INSERT INTO employee VALUES (5, 'Euclides', '10101010', 1, 2000, 'God');
INSERT INTO employee VALUES (6, 'Fátima', '12344321', 0, 2500, 'God');
INSERT INTO employee VALUES (7, 'Gêngis Khan', '11621227', 6500, 3500, 'God');
INSERT INTO employee VALUES (8, 'Helen', '99999999', 1, 7500, 'God');

CREATE TABLE audit (
    employee_id INT,
    cpf CHAR(12) NOT NULL,
    department_number SMALLINT NOT NULL,
    salary DECIMAL(10, 2),
    supervisor CHAR(12),
    event INT,
    user_name VARCHAR,
    date DATE
);
