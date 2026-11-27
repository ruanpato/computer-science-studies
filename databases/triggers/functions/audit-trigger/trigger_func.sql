CREATE FUNCTION auditoriaTrig()
RETURNS trigger AS $$
	BEGIN
	IF (TG_OP = 'INSERT') THEN
		INSERT INTO auditoria VALUES(NEW.id, NEW.cpf, NEW.Num_Departamento, NEW.Salario, NEW.Supervisor, 1, NEW.Nome, current_date);
		RETURN NEW;
	ELSIF (TG_OP = 'UPDATE') THEN
		INSERT INTO auditoria VALUES(NEW.id, NEW.cpf, NEW.Num_Departamento, NEW.Salario, NEW.Supervisor, 2, NEW.Nome, current_date);
		RETURN NEW;
	ELSIF (TG_OP = 'DELETE') THEN
		INSERT INTO auditoria VALUES(OLD.id, OLD.cpf, OLD.Num_Departamento, OLD.Salario, OLD.Supervisor, 3, OLD.Nome, current_date);
		RETURN OLD;
	END IF;

	END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER auditoriaTrigger BEFORE INSERT OR UPDATE OR DELETE ON EMPREGADO
	FOR EACH ROW EXECUTE PROCEDURE auditoriaTrig();