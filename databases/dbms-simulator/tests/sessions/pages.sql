-- options: --page-size 256
-- A page of rows, a long value in pages of its own, and what a deletion leaves, drawn byte by byte.
-- fails
CREATE TABLE pets (id INTEGER, name TEXT, biography TEXT);
INSERT INTO pets VALUES (1, 'Capivara', 'calm'), (2, 'Duck', REPEAT('quack ', 100)), (3, 'Yeti', 'shy');
.page pets 1
.page pets.values 1
.page pets.values 3
SELECT id, name FROM pets WHERE id = 2;
SELECT id, biography FROM pets WHERE id = 2;
DELETE FROM pets WHERE name = 'Duck';
.page pets 1
.page pets.values 1
INSERT INTO pets VALUES (4, 'Boto', REPEAT('ha', 20));
.page pets 1
.page pets 2
.page pets.index 1
.page pets.nothing 1
