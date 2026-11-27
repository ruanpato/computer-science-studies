CREATE FUNCTION atualizaN(integer, real) 
RETURNS void AS $$
	BEGIN
		UPDATE dados SET salary = salary+salary*(($2)/100) WHERE id = $1;
	END;
$$ LANGUAGE plpgsql;