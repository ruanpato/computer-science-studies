entity SUM4Bits is
	port(x, y : in bit_vector(3 downto 0);
	       Ci : in bit;
	        R : out bit_vector(3 downto 0);
	       Ct : out bit);
end entity SUM4Bits;

architecture ASUM4Bits of SUM4Bits is
	component UCL8 is
		port(x, y : in bit_vector(3 downto 0);
		       Ci : in bit;
			z : out bit_vector(3 downto 1);
		       Ct : out bit); 
	end component UCL8;
	signal z : bit_vector(3 downto 1);
begin
	m : UCL8 port map (x, y, Ci, z, Ct);
	R(0) <= x(0) xor y(0) xor Ci;
	R(1) <= x(1) xor y(1) xor z(1);
	R(2) <= x(2) xor y(2) xor z(2);
	R(3) <= x(3) xor y(3) xor z(3);
end architecture ASUM4Bits;