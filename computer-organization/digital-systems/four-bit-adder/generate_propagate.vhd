entity Cgp is
	port(X, Y : in bit_vector(3 downto 0); 
	M, N : out bit_vector(3 downto 0));
end Cgp;

architecture ACgp of Cgp is
begin
	N <= X xor Y;
	M <= X and Y;
end architecture ACgp;
