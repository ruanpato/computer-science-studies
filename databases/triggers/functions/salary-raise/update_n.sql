CREATE FUNCTION update_n(INTEGER, REAL)
RETURNS VOID AS $$
BEGIN
    UPDATE data
    SET salary = salary + salary * (($2) / 100)
    WHERE id = $1;
END;
$$ LANGUAGE plpgsql;
