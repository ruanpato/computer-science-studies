CREATE FUNCTION update_n_10() 
RETURNS trigger AS $$
	BEGIN
		NEW.salary = NEW.salary*1.1;
		RETURN NEW;
	END;
$$ LANGUAGE plpgsql;