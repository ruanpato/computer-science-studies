entity UL is
	port(X, Y : in bit_vector(3 downto 0);
		 C : in bit;
		 S : out bit_vector(3 downto 0);
		 Gen, Prop : out bit); 
end UL;

architecture AUL of UL is

	component Cgp 
		port(X, Y : in bit_vector(3 downto 0);
		M, N : out bit_vector(3 downto 0));
	end component Cgp;

	signal G, P : bit_vector(3 downto 0);

begin

	x0 : Cgp PorT MAP(X, Y, G, P);

	S(0) <= C xor P(0);
	S(1) <= ((C and P(0)) or G(0)) xor P(1);
	S(2) <= P(2) xor ((C and P(0) and P(1)) or (P(1) and G(0)) or G(1));
	S(3) <= P(3) xor ((C and P(0) and P(1) and P(2)) or (P(1) and P(2) and G(0)) or (P(2) and G(1)) or G(2));
	Gen <= (G(1) AND P(2) AND P(3)) OR (G(0) AND P(1) AND P(2) AND P(3)) OR (G(2) AND P(3)) OR G(3);
	Prop <= P(0) AND P(1) AND P(2) AND P(3);

end architecture AUL;

