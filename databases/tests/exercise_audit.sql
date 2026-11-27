-- Inserts, updates and deletes one employee, then shows what the trigger wrote to audit.
INSERT INTO employee VALUES (9, 'Iara', '55555555', 1, 4000, 'God');
UPDATE employee SET salary = 4400 WHERE id = 9;
DELETE FROM employee WHERE id = 9;
SELECT employee_id, salary, event, user_name, date = current_date AS today FROM audit ORDER BY event;
