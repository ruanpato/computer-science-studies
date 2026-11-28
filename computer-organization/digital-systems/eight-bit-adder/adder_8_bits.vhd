entity SUM8Bits is
	port(x, y : in bit_vector(7 downto 0);
	       Ci : in bit;
		R : out bit_vector(7 downto 0);
	       Ct : out bit);
end entity SUM8Bits;

architecture ASUM8Bits of SUM8Bits is

	component SUM4Bits is
		port(x, y : in bit_vector(3 downto 0);
		       Ci : in bit;
		        R : out bit_vector(3 downto 0);
		       Ct : out bit);
	end component SUM4Bits;

	signal Ct0 : bit;
begin 
	m0 : SUM4Bits port map (x(3 downto 0), y(3 downto 0), Ci, R(3 downto 0), Ct0);
	m1 : SUM4Bits port map (x(7 downto 4), y(7 downto 4), Ct0, R(7 downto 4), Ct);
end architecture ASUM8bits;