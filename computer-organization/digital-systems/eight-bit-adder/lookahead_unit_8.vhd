entity lookahead_unit_8 is
    port (x, y : in bit_vector(3 downto 0);
        carry_in : in bit;
        carry : out bit_vector(3 downto 1);
        carry_out : out bit);
end entity lookahead_unit_8;

architecture dataflow of lookahead_unit_8 is

    component generate_propagate_8
        port (x, y : in bit_vector(3 downto 0);
            gen, prop : out bit_vector(3 downto 0));
    end component generate_propagate_8;

    signal gen, prop : bit_vector(3 downto 0);

begin

    gp : generate_propagate_8 port map (x, y, gen, prop);

    carry(1) <= gen(0) or (prop(0) and carry_in);
    carry(2) <= gen(1) or (prop(1) and (gen(0) or (prop(0) and carry_in)));
    carry(3) <= gen(2) or (prop(2) and (gen(1) or (prop(1) and (gen(0) or (prop(0) and carry_in)))));
    carry_out <= gen(3) or (prop(3) and (gen(2) or (prop(2) and (gen(1) or (prop(1) and (gen(0) or (prop(0) and carry_in)))))));

end architecture dataflow;
