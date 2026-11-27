CREATE FUNCTION update_n_10()
RETURNS TRIGGER AS $$
BEGIN
    NEW.salary = NEW.salary * 1.1;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
