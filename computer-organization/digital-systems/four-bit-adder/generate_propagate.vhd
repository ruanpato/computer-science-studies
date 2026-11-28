entity generate_propagate is
    port (x, y : in bit_vector(3 downto 0);
        gen, prop : out bit_vector(3 downto 0));
end entity generate_propagate;

architecture dataflow of generate_propagate is
begin
    prop <= x xor y;
    gen <= x and y;
end architecture dataflow;
