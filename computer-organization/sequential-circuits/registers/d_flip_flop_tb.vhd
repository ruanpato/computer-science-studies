-- Checks the D flip-flop: it samples d only on the rising edge, enable = '0' holds the value, and clear acts
-- without a clock edge and wins over one.
library ieee;
use ieee.std_logic_1164.all;
use std.textio.all;

entity d_flip_flop_tb is
end entity d_flip_flop_tb;

architecture directed of d_flip_flop_tb is
    signal clock, clear, d, q : std_logic := '0';
    signal enable : std_logic := '1';
begin

    flip_flop : entity work.d_flip_flop port map (clock, clear, enable, d, q);

    check : process
        variable checked : natural := 0;

        procedure expect (value : std_logic; what : string) is
        begin
            wait for 1 ns;
            assert q = value report what & ": q is " & to_string(q) severity error;
            checked := checked + 1;
        end procedure expect;
    begin
        clear <= '1';
        expect('0', "clear without a clock edge puts q at 0");
        clear <= '0';
        d <= '1';
        expect('0', "d = 1 does not pass before the edge");
        clock <= '1';
        expect('1', "the rising edge stores d = 1");
        d <= '0';
        expect('1', "d may change while the clock is high");
        clock <= '0';
        expect('1', "the falling edge stores nothing");
        enable <= '0';
        wait for 1 ns;
        clock <= '1';
        expect('1', "without enable the edge keeps a 1");
        clock <= '0';
        enable <= '1';
        wait for 1 ns;
        clock <= '1';
        expect('0', "with enable the edge stores d = 0");
        clock <= '0';
        d <= '1';
        wait for 1 ns;
        clock <= '1';
        expect('1', "the edge stores d = 1 again");
        clear <= '1';
        expect('0', "clear while the clock is high puts q at 0");
        clock <= '0';
        wait for 1 ns;
        clock <= '1';
        expect('0', "clear wins over a rising edge with d = 1");
        clock <= '0';
        clear <= '0';
        enable <= '0';
        wait for 1 ns;
        clock <= '1';
        expect('0', "without enable the edge keeps a 0");
        write(output, "d_flip_flop: " & integer'image(checked) & " situations checked" & LF);
        wait;
    end process check;

end architecture directed;
