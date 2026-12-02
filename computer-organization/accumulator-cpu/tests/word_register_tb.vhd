-- Checks the register: it takes a word only on an edge with load at 1, and clear empties it without an edge.
library ieee;
use ieee.std_logic_1164.all;
use std.textio.all;

entity word_register_tb is
end entity word_register_tb;

architecture directed of word_register_tb is
    signal clock, clear, load : std_logic := '0';
    signal d, q : std_logic_vector(15 downto 0) := (others => '0');
begin
    word_register : entity work.word_register port map (clock, clear, load, d, q);

    check : process
        procedure tick is
        begin
            wait for 5 ns;
            clock <= '1';
            wait for 5 ns;
            clock <= '0';
        end procedure tick;

        procedure expect (value : std_logic_vector; what : string) is
        begin
            assert q = value report what & ": q is " & to_hstring(q) severity error;
        end procedure expect;
    begin
        clear <= '1';
        wait for 1 ns;
        expect(x"0000", "after clear");
        clear <= '0';
        d <= x"CAFE";
        tick;
        expect(x"0000", "an edge without load");
        load <= '1';
        wait for 1 ns;
        expect(x"0000", "load without an edge");
        tick;
        expect(x"CAFE", "an edge with load");
        d <= x"5A5A";
        load <= '0';
        tick;
        expect(x"CAFE", "another word, without load");
        load <= '1';
        tick;
        expect(x"5A5A", "another word, with load");
        clear <= '1';
        wait for 1 ns;
        expect(x"0000", "clear between two edges");
        write(output, "word_register: 7 situations checked" & LF);
        wait;
    end process check;
end architecture directed;
