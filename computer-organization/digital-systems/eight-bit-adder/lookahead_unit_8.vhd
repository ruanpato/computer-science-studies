entity UCL8 is
	port(x, y : in bit_vector(3 downto 0);
		 Ci : in bit;
		 z : out bit_vector(3 downto 1);
		 Ct : out bit); 
end entity UCL8;

architecture AUCL8 of UCL8 is

	component GAP8
		port(x, y : in bit_vector(3 downto 0);
		T, U : out bit_vector(3 downto 0));
	end component GAP8;

	signal T, U : bit_vector(3 downto 0);

begin

	x0 : GAP8 PorT MAP(x, y, T, U);

	z(1) <= T(0) or (U(0) and Ci);
	z(2) <= T(1) or (U(1) and (T(0) or (U(0) and Ci)));
	z(3) <= T(2) or (U(2) and (T(1) or (U(1) and (T(0) or (U(0) and Ci)))));
	Ct   <= T(3) or (U(3) and (T(2) or (U(2) and (T(1) or (U(1) and (T(0) or (U(0) and Ci)))))));

end architecture AUCL8;