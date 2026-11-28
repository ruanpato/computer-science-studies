entity generate_propagate_8 is
    port (x, y : in bit_vector(3 downto 0);
        gen, prop : out bit_vector(3 downto 0));
end entity generate_propagate_8;

architecture dataflow of generate_propagate_8 is
begin
    prop <= x xor y;
    gen <= x and y;
end architecture dataflow;
