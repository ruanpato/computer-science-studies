-- The functions in triggers/functions/salary-raise use a table named data that is not in the repository.
-- This is the smallest table they work on: an id and a salary.
CREATE TABLE data (
    id INTEGER PRIMARY KEY,
    salary REAL NOT NULL
);
INSERT INTO data VALUES (1, 1000), (2, 2000), (3, 3000);
