entity adder_8_bits is
    port (x, y : in bit_vector(7 downto 0);
        carry_in : in bit;
        sum : out bit_vector(7 downto 0);
        carry_out : out bit);
end entity adder_8_bits;

architecture structural of adder_8_bits is

    component adder_4_bits is
        port (x, y : in bit_vector(3 downto 0);
            carry_in : in bit;
            sum : out bit_vector(3 downto 0);
            carry_out : out bit);
    end component adder_4_bits;

    signal carry_middle : bit;
begin
    low : adder_4_bits port map (x(3 downto 0), y(3 downto 0), carry_in, sum(3 downto 0), carry_middle);
    high : adder_4_bits port map (x(7 downto 4), y(7 downto 4), carry_middle, sum(7 downto 4), carry_out);
end architecture structural;
