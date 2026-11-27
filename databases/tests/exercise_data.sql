-- Runs each function on the sample table, then inserts a row through the trigger.
SELECT update_10();
SELECT update_n(2, 50);
INSERT INTO data VALUES (4, 4000);
SELECT id, salary FROM data ORDER BY id;
