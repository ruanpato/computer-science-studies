-- Checks the 3-bit asynchronous counter: it counts from 0 to 7 and wraps, clear works between edges, and
-- with 2 ns per flip-flop the step from 3 to 4 goes through 2 and 0, because the carry ripples.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;

entity ripple_counter_tb is
end entity ripple_counter_tb;

architecture directed of ripple_counter_tb is
    signal clock, clear : std_logic := '0';
    signal count : std_logic_vector(2 downto 0);
begin

    counter : entity work.ripple_counter
        generic map (delay => 2 ns)
        port map (clock, clear, count);

    check : process
        variable checked : natural := 0;

        procedure expect (value : natural; what : string) is
        begin
            assert to_integer(unsigned(count)) = value and not is_x(count)
                report what & ": the count is " & to_string(count) & " and not " & integer'image(value)
                severity error;
            checked := checked + 1;
        end procedure expect;

        procedure tick is
        begin
            clock <= '1';
            wait for 10 ns;
            clock <= '0';
            wait for 10 ns;
        end procedure tick;
    begin
        clear <= '1';
        wait for 10 ns;
        expect(0, "clear puts the count at 0");
        tick;
        expect(0, "clock edges do nothing while clear is 1");
        clear <= '0';
        for edge in 1 to 20 loop
            tick;
            expect(edge mod 8, "after edge " & integer'image(edge));
        end loop;

        -- The count is 4 now. Seven more edges take it to 3.
        for edge in 1 to 7 loop
            tick;
        end loop;
        expect(3, "before the long carry");
        clock <= '1';
        wait for 1 ns;
        expect(3, "1 ns after the edge no flip-flop has changed");
        wait for 2 ns;
        expect(2, "3 ns after the edge only bit 0 has changed");
        wait for 2 ns;
        expect(0, "5 ns after the edge bits 0 and 1 have changed");
        wait for 2 ns;
        expect(4, "7 ns after the edge the count has settled");
        clock <= '0';
        wait for 10 ns;

        tick;
        tick;
        tick;
        expect(7, "before the clear");
        clear <= '1';
        wait for 3 ns;
        expect(0, "clear takes every flip-flop to 0 at once, without an edge");
        clear <= '0';
        wait for 10 ns;
        expect(0, "the fall of a bit during a clear is not counted");
        tick;
        expect(1, "counting starts again from 0");
        write(output, "ripple_counter: " & integer'image(checked) & " counts checked" & LF);
        wait;
    end process check;

end architecture directed;
