-- What is wrong gets a sentence that says what to do, and changes nothing.
-- fails
SELEC * FROM pets;
SELECT * FROM pets;
CREATE TABLE pets (id INTEGER, name TEXT);
CREATE TABLE pets (id INTEGER);
CREATE TABLE more (id INTEGER, id TEXT);
CREATE TABLE more (price REAL);
INSERT INTO pets VALUES (1);
INSERT INTO pets VALUES ('Duck', 1);
INSERT INTO pets VALUES (1, 'Duck'), (2, 3);
INSERT INTO pets VALUES (99999999999999999999, 'Duck');
SELECT age FROM pets;
SELECT * FROM pets WHERE id = 'one';
SELECT * FROM pets WHERE id LIKE 1;
CREATE INDEX ON pets (name);
CREATE INDEX ON pets (id);
CREATE INDEX ON pets (id);
.page pets 1
.page pets one
.tree dragons
.cache 0
.cache a lot
.index maybe
.compare DELETE FROM pets;
.dance
SELECT COUNT(*) FROM pets;
SELECT * FROM pets WHERE name = 'never ends;
