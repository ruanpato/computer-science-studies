entity TSUM8Bits is
end entity TSUM8Bits;

architecture TASUM8Bits of TSUM8Bits is

	component SUM8Bits is
		port(x, y : in bit_vector(7 downto 0);
			 Ci : in bit;
			 R : out bit_vector(7 downto 0);
			 Ct : out bit);
	end component SUM8Bits;

	signal x, y, R : bit_vector(7 downto 0);
	signal Ci, Ct : bit;

begin

	x <= "11110000",
		 "01010101" after 11 ns,
		 "00100101" after 22 ns,
		 "00000100" after 33 ns,
		 "11100011" after 44 ns,
		 "10001001" after 55 ns,
		 "10001010" after 66 ns,
		 "11100010" after 77 ns,
		 "00000000" after 88 ns,
		 "00000000" after 99 ns;

	y <= "11110000",
		 "01010101" after 11 ns,
		 "00100101" after 22 ns,
		 "00000100" after 33 ns,
		 "01011010" after 44 ns,
		 "11010010" after 55 ns,
		 "11111111" after 66 ns,
		 "11100011" after 77 ns,
		 "00000000" after 88 ns,
		 "00000000" after 99 ns;

	Ci <= '0',
		   '1' after 77 ns;

	M : SUM8Bits port map (x, y, Ci, R, Ct);

end architecture TASUM8Bits;