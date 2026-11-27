CREATE FUNCTION update_n(integer, real) 
RETURNS void AS $$
	BEGIN
		UPDATE data SET salary = salary+salary*(($2)/100) WHERE id = $1;
	END;
$$ LANGUAGE plpgsql;