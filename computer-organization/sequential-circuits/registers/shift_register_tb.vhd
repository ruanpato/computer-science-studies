-- Checks the 4-bit shift register against a list of the last four bits sent, on the 256 sequences of eight
-- bits, each after a clear, with the register disabled for one edge in the middle.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;

entity shift_register_tb is
end entity shift_register_tb;

architecture exhaustive of shift_register_tb is
    signal clock, clear, serial_in : std_logic := '0';
    signal enable : std_logic := '1';
    signal q : std_logic_vector(3 downto 0);
begin

    register_4 : entity work.shift_register port map (clock, clear, enable, serial_in, q);

    check : process
        variable bits : std_logic_vector(7 downto 0);
        variable window : std_logic_vector(3 downto 0);
        variable checked : natural := 0;

        procedure tick is
        begin
            wait for 5 ns;
            clock <= '1';
            wait for 5 ns;
            clock <= '0';
        end procedure tick;

        procedure expect_window (after_bits : integer) is
        begin
            assert q = window
                report "after " & integer'image(after_bits) & " bits of " & to_string(bits) & " q is "
                & to_string(q) & " and not " & to_string(window) severity error;
            checked := checked + 1;
        end procedure expect_window;
    begin
        for number in 0 to 255 loop
            bits := std_logic_vector(to_unsigned(number, 8));
            window := "0000";
            clear <= '1';
            wait for 1 ns;
            clear <= '0';
            expect_window(0);
            for i in 7 downto 0 loop
                serial_in <= bits(i);
                tick;
                window := bits(i) & window(3 downto 1);
                expect_window(8 - i);
                if i = 4 then
                    enable <= '0';
                    serial_in <= not bits(i);
                    tick;
                    expect_window(4);
                    enable <= '1';
                end if;
            end loop;
        end loop;
        write(output, "shift_register: " & integer'image(checked) & " values of q checked" & LF);
        wait;
    end process check;

end architecture exhaustive;
