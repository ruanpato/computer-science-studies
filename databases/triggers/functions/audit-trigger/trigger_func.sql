CREATE FUNCTION audit_trig()
RETURNS TRIGGER AS $$
BEGIN
    IF (TG_OP = 'INSERT') THEN
        INSERT INTO audit
        VALUES (NEW.id, NEW.cpf, NEW.department_number, NEW.salary, NEW.supervisor, 1, NEW.name, CURRENT_DATE);
        RETURN NEW;
    ELSIF (TG_OP = 'UPDATE') THEN
        INSERT INTO audit
        VALUES (NEW.id, NEW.cpf, NEW.department_number, NEW.salary, NEW.supervisor, 2, NEW.name, CURRENT_DATE);
        RETURN NEW;
    ELSIF (TG_OP = 'DELETE') THEN
        INSERT INTO audit
        VALUES (OLD.id, OLD.cpf, OLD.department_number, OLD.salary, OLD.supervisor, 3, OLD.name, CURRENT_DATE);
        RETURN OLD;
    END IF;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER audit_trigger
BEFORE INSERT OR UPDATE OR DELETE ON employee
FOR EACH ROW EXECUTE PROCEDURE audit_trig();
