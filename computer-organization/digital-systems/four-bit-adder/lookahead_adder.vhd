entity lookahead_adder is
    port (x, y : in bit_vector(3 downto 0);
        carry_in : in bit;
        sum : out bit_vector(3 downto 0);
        group_generate, group_propagate : out bit);
end entity lookahead_adder;

architecture dataflow of lookahead_adder is

    component generate_propagate
        port (x, y : in bit_vector(3 downto 0);
            gen, prop : out bit_vector(3 downto 0));
    end component generate_propagate;

    signal gen, prop : bit_vector(3 downto 0);

begin

    gp : generate_propagate port map (x, y, gen, prop);

    sum(0) <= carry_in xor prop(0);
    sum(1) <= ((carry_in and prop(0)) or gen(0)) xor prop(1);
    sum(2) <= prop(2) xor ((carry_in and prop(0) and prop(1)) or (prop(1) and gen(0)) or gen(1));
    sum(3) <= prop(3) xor ((carry_in and prop(0) and prop(1) and prop(2)) or (prop(1) and prop(2) and gen(0)) or (prop(2) and gen(1)) or gen(2));
    group_generate <= (gen(1) and prop(2) and prop(3)) or (gen(0) and prop(1) and prop(2) and prop(3)) or (gen(2) and prop(3)) or gen(3);
    group_propagate <= prop(0) and prop(1) and prop(2) and prop(3);

end architecture dataflow;
