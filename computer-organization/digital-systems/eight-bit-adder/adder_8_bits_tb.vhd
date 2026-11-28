library ieee;
use ieee.numeric_bit_unsigned.all;

entity adder_8_bits_tb is
end entity adder_8_bits_tb;

architecture stimulus of adder_8_bits_tb is

    component adder_8_bits is
        port (x, y : in bit_vector(7 downto 0);
            carry_in : in bit;
            sum : out bit_vector(7 downto 0);
            carry_out : out bit);
    end component adder_8_bits;

    signal x, y, sum : bit_vector(7 downto 0);
    signal carry_in, carry_out : bit;

begin

    x <= "11110000",
        "01010101" after 11 ns,
        "00100101" after 22 ns,
        "00000100" after 33 ns,
        "11100011" after 44 ns,
        "10001001" after 55 ns,
        "10001010" after 66 ns,
        "11100010" after 77 ns,
        "00000000" after 88 ns,
        "00000000" after 99 ns;

    y <= "11110000",
        "01010101" after 11 ns,
        "00100101" after 22 ns,
        "00000100" after 33 ns,
        "01011010" after 44 ns,
        "11010010" after 55 ns,
        "11111111" after 66 ns,
        "11100011" after 77 ns,
        "00000000" after 88 ns,
        "00000000" after 99 ns;

    carry_in <= '0',
        '1' after 77 ns;

    adder : adder_8_bits port map (x, y, carry_in, sum, carry_out);

    check : process
    begin
        wait on x, y, carry_in;
        wait for 1 ns;
        assert to_integer(carry_out & sum) = to_integer(x) + to_integer(y) + bit'pos(carry_in)
            report to_string(x) & " + " & to_string(y) & " + " & to_string(carry_in) & " gave "
            & to_string(carry_out) & " " & to_string(sum) severity error;
    end process;

end architecture stimulus;
