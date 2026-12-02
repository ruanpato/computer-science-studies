-- Checks the 6-bit adder on every pair of operands, with and without a carry in, against integer arithmetic.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;

entity signed_adder_tb is
end entity signed_adder_tb;

architecture exhaustive of signed_adder_tb is
    constant width : positive := 6;
    constant lowest : integer := -2 ** (width - 1);
    constant highest : integer := 2 ** (width - 1) - 1;

    signal x, y, sum : std_logic_vector(width - 1 downto 0) := (others => '0');
    signal carry_in, carry_out, overflow : std_logic := '0';
begin

    adder : entity work.signed_adder
        generic map (width => width)
        port map (x, y, carry_in, sum, carry_out, overflow);

    check : process
        variable true_sum, unsigned_sum, checked : integer := 0;
        variable wraps : natural := 0;
    begin
        for carry in 0 to 1 loop
            for a in lowest to highest loop
                for b in lowest to highest loop
                    x <= std_logic_vector(to_signed(a, width));
                    y <= std_logic_vector(to_signed(b, width));
                    carry_in <= '1' when carry = 1 else '0';
                    wait for 1 ns;

                    true_sum := a + b + carry;
                    unsigned_sum := to_integer(unsigned(x)) + to_integer(unsigned(y)) + carry;
                    assert (overflow = '1') = (true_sum < lowest or true_sum > highest) and not is_x(overflow)
                        report integer'image(a) & " + " & integer'image(b) & " + " & integer'image(carry)
                        & " gave overflow " & to_string(overflow) severity error;
                    assert (carry_out = '1') = (unsigned_sum >= 2 ** width) and not is_x(carry_out)
                        report integer'image(a) & " + " & integer'image(b) & " + " & integer'image(carry)
                        & " gave carry_out " & to_string(carry_out) severity error;
                    if overflow = '1' then
                        -- The sum wraps around by 2 ** width.
                        wraps := wraps + 1;
                        true_sum := true_sum - 2 ** width when true_sum > 0 else true_sum + 2 ** width;
                    end if;
                    assert to_integer(signed(sum)) = true_sum and not is_x(sum)
                        report integer'image(a) & " + " & integer'image(b) & " + " & integer'image(carry)
                        & " gave " & to_string(sum) severity error;
                    checked := checked + 1;
                end loop;
            end loop;
        end loop;
        write(output, "signed_adder: " & integer'image(checked) & " sums checked, "
            & integer'image(wraps) & " of them overflow" & LF);
        wait;
    end process check;

end architecture exhaustive;
