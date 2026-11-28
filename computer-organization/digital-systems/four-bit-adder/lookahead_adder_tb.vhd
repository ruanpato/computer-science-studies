library ieee;
use ieee.numeric_bit_unsigned.all;

entity lookahead_adder_tb is
end entity lookahead_adder_tb;

architecture stimulus of lookahead_adder_tb is

    component lookahead_adder is
        port (x, y : in bit_vector(3 downto 0);
            carry_in : in bit;
            sum : out bit_vector(3 downto 0);
            group_generate, group_propagate : out bit);
    end component lookahead_adder;

    signal x, y, sum : bit_vector(3 downto 0);
    signal carry_in, group_generate, group_propagate : bit;

begin

    x <= "0000",
        "0010" after 10 ns,
        "0001" after 20 ns,
        "0100" after 30 ns,
        "0101" after 40 ns,
        "1111" after 50 ns,
        "0111" after 60 ns,
        "0010" after 70 ns,
        "1001" after 80 ns,
        "0011" after 90 ns,
        "0100" after 100 ns,
        "0000" after 110 ns;

    y <= "0000",
        "0001" after 10 ns,
        "1000" after 20 ns,
        "0010" after 30 ns,
        "1111" after 40 ns,
        "1111" after 50 ns,
        "0010" after 60 ns,
        "0101" after 70 ns,
        "1110" after 80 ns,
        "0101" after 90 ns,
        "0001" after 100 ns,
        "0000" after 110 ns;

    carry_in <= '0',
        '0' after 10 ns,
        '0' after 20 ns,
        '0' after 30 ns,
        '0' after 40 ns,
        '0' after 50 ns,
        '0' after 60 ns,
        '1' after 70 ns,
        '1' after 80 ns,
        '1' after 90 ns,
        '0' after 100 ns,
        '0' after 110 ns;

    adder : lookahead_adder port map (x, y, carry_in, sum, group_generate, group_propagate);

    check : process
        variable total : natural;
    begin
        wait on x, y, carry_in;
        wait for 1 ns;
        total := to_integer(x) + to_integer(y) + bit'pos(carry_in);
        assert to_integer(sum) = total mod 16
            report to_string(x) & " + " & to_string(y) & " + " & to_string(carry_in) & " gave " & to_string(sum)
            severity error;
        assert (group_generate = '1') = (to_integer(x) + to_integer(y) >= 16)
            report "group_generate is " & to_string(group_generate) & " for " & to_string(x) & " + " & to_string(y)
            severity error;
        assert (group_propagate = '1') = ((x xor y) = "1111")
            report "group_propagate is " & to_string(group_propagate) & " for " & to_string(x) & " + " & to_string(y)
            severity error;
    end process;

end architecture stimulus;
