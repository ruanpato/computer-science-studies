-- Adds two given numbers with the 6-bit adder and prints every output in binary and in decimal.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;

entity adder_player is
    generic (a, b : integer := 0);
end entity adder_player;

architecture play of adder_player is
    signal x, y, sum : std_logic_vector(5 downto 0);
    signal carry_out, overflow : std_logic;
begin
    x <= std_logic_vector(to_signed(a, 6));
    y <= std_logic_vector(to_signed(b, 6));

    adder : entity work.signed_adder port map (x, y, '0', sum, carry_out, overflow);

    print : process
        procedure show (label_text : string; value : std_logic_vector) is
        begin
            write(output, label_text & to_string(value) & "  " & integer'image(to_integer(signed(value))) & LF);
        end procedure show;
    begin
        wait for 1 ns;
        show("x         ", x);
        show("y         ", y);
        show("sum       ", sum);
        write(output, "carry out " & to_string(carry_out) & LF);
        write(output, "overflow  " & to_string(overflow) & LF);
        if overflow = '1' then
            write(output, integer'image(a + b) & " does not fit in six bits, which go from -32 to 31" & LF);
        end if;
        wait;
    end process print;
end architecture play;
