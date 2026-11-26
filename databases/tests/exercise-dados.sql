-- Runs each function on the sample table, then inserts a row through the trigger.
SELECT atualiza10();
SELECT atualizaN(2, 50);
INSERT INTO dados VALUES (4, 4000);
SELECT id, salary FROM dados ORDER BY id;
