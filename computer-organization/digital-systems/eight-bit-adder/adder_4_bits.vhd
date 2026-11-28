entity adder_4_bits is
    port (x, y : in bit_vector(3 downto 0);
        carry_in : in bit;
        sum : out bit_vector(3 downto 0);
        carry_out : out bit);
end entity adder_4_bits;

architecture structural of adder_4_bits is
    component lookahead_unit_8 is
        port (x, y : in bit_vector(3 downto 0);
            carry_in : in bit;
            carry : out bit_vector(3 downto 1);
            carry_out : out bit);
    end component lookahead_unit_8;
    signal carry : bit_vector(3 downto 1);
begin
    lookahead : lookahead_unit_8 port map (x, y, carry_in, carry, carry_out);
    sum(0) <= x(0) xor y(0) xor carry_in;
    sum(1) <= x(1) xor y(1) xor carry(1);
    sum(2) <= x(2) xor y(2) xor carry(2);
    sum(3) <= x(3) xor y(3) xor carry(3);
end architecture structural;
