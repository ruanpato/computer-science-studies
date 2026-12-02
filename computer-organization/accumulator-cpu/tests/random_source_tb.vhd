-- Checks the random source: its first numbers, worked out by hand from the feedback, and that the 16 bits of its
-- register go through 65535 different values before the first one comes back.
library ieee;
use ieee.std_logic_1164.all;
use std.textio.all;
use work.cpu_types.all;

entity random_source_tb is
end entity random_source_tb;

architecture whole_period of random_source_tb is
    signal clock, clear : std_logic := '0';
    signal number : word;
begin
    source : entity work.random_source port map (clock, clear, number);

    check : process
        alias q is <<signal source.q : word>>;
        -- While bits 0, 2, 3 and 5 are all zero, a one enters at the top.
        constant first : word_array(0 to 3) := (x"0000", x"8000", x"C000", x"E000");
        variable steps : natural := 0;
        constant zero : word := (others => '0');
    begin
        clear <= '1';
        wait for 1 ns;
        clear <= '0';
        wait for 1 ns;
        loop
            if steps <= first'high then
                assert q = first(steps) report "step " & integer'image(steps) & ": " & to_hstring(q) severity error;
            end if;
            assert number = ('0' & q(14 downto 0)) report "the number is not the register without its top bit" severity error;
            clock <= '1';
            wait for 1 ns;
            clock <= '0';
            wait for 1 ns;
            steps := steps + 1;
            exit when q = zero or steps > 65535;
        end loop;
        assert steps = 65535 report "back at the start after " & integer'image(steps) & " steps" severity error;
        write(output, "random_source: period of " & integer'image(steps) & " checked" & LF);
        wait;
    end process check;
end architecture whole_period;
