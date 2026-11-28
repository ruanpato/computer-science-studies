entity TSoma is
	end entity TSoma;

architecture ATSoma of TSoma is


	component UL is
		port(X, Y : in bit_vector(3 downto 0);
			 C : in bit;
			 S : out bit_vector(3 downto 0);
			 Gen, Prop : out bit); 
	end component UL;

	signal X, Y, S : bit_vector(3 downto 0);
	signal Z, Cre, BT: bit;

begin 

	X <= "0000",
		 "0010" after 10 ns,
		 "0001" after 20 ns,
		 "0100" after 30 ns,
		 "0101" after 40 ns,
		 "1111" after 50 ns,
		 "0111" after 60 ns,
		 "0010" after 70 ns,
		 "1001" after 80 ns,
		 "0011" after 90 ns,
		 "0100" after 100 ns,
		 "0000" after 110 ns;

	Y <= "0000",
		 "0001" after 10 ns,
		 "1000" after 20 ns,
		 "0010" after 30 ns,
		 "1111" after 40 ns,
		 "1111" after 50 ns,
		 "0010" after 60 ns,
		 "0101" after 70 ns,
		 "1110" after 80 ns,
		 "0101" after 90 ns,
		 "0001" after 100 ns,
		 "0000" after 110 ns;

	Z <= '0',
		 '0' after 10 ns,
		 '0' after 20 ns,
		 '0' after 30 ns,
		 '0' after 40 ns,
		 '0' after 50 ns,
		 '0' after 60 ns,
		 '1' after 70 ns,
		 '1' after 80 ns,
		 '1' after 90 ns,
		 '0' after 100 ns,
		 '0' after 110 ns;

	M : UL PORT MAP (X, Y, Z, S, Cre, BT);

end architecture ATSoma;
