-- The functions in triggers/functions/salary-raise use a table named dados that is not in the repository.
-- This is the smallest table they work on: an id and a salary.
CREATE TABLE dados (id integer PRIMARY KEY, salary real NOT NULL);
INSERT INTO dados VALUES (1, 1000), (2, 2000), (3, 3000);
