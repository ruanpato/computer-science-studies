CREATE FUNCTION atualiza10()
RETURNS void AS $$
	BEGIN
		UPDATE dados SET salary = salary*1.1;
	END;
$$ LANGUAGE plpgsql;