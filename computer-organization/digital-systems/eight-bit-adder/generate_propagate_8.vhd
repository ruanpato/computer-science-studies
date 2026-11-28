entity GAP8 is
	port(x, y : in bit_vector(3 downto 0);
	     T, U : out bit_vector(3 downto 0));
end entity GAP8;

architecture AGAP8 of GAP8 is
begin
	U <= x xor y;
	T <= x and y;
end architecture AGAP8;
