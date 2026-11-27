CREATE FUNCTION update_10()
RETURNS void AS $$
	BEGIN
		UPDATE data SET salary = salary*1.1;
	END;
$$ LANGUAGE plpgsql;