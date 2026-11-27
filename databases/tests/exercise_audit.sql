-- Inserts, updates and deletes one employee, then shows what the trigger wrote to auditoria.
INSERT INTO empregado VALUES (9, 'Iara', '55555555', 1, 4000, 'God');
UPDATE empregado SET salario = 4400 WHERE id = 9;
DELETE FROM empregado WHERE id = 9;
SELECT empregado_id, salario, evento, usuario, date = current_date AS today FROM auditoria ORDER BY evento;
