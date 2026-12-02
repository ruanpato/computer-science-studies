-- Plays the same beats to the Moore and to the Mealy machine and prints their states beat by beat. In the
-- string of beats, 1 is a knock, 0 a rest and ^ a knock that stops before the clock edge. A beat takes
-- 12 ns: the input changes when the clock falls, and the edge comes in the middle of the beat.
library ieee;
use ieee.std_logic_1164.all;
use std.textio.all;
use work.knock_states.all;

entity knock_player is
    generic (beats : string := "1101101");
end entity knock_player;

architecture play of knock_player is
    signal clock, clear, knock, mealy_open, moore_open : std_logic := '0';
begin
    mealy : entity work.knock_detector_mealy port map (clock, clear, knock, mealy_open);
    moore : entity work.knock_detector_moore port map (clock, clear, knock, moore_open);

    clear <= '1', '0' after 1 ns;

    send : process
        alias moore_now is <<signal moore.state : moore_state>>;
        alias mealy_now is <<signal mealy.state : mealy_state>>;
        variable row : line;

        procedure column (text_value : string; width : natural) is
        begin
            write(row, text_value, left, width);
        end procedure column;

        function yes_or_no (value : std_logic) return string is
        begin
            if value = '1' then
                return "yes";
            end if;
            return "no";
        end function yes_or_no;
    begin
        write(output, "beat  knock  Mealy state  opens now  Moore state after the edge  open" & LF);
        for i in beats'range loop
            clock <= '0';
            knock <= '0' when beats(i) = '0' else '1';
            wait for 2 ns;
            write(row, i, right, 4);
            column("  " & beats(i), 9);
            column(mealy_state'image(mealy_now), 13);
            column(yes_or_no(mealy_open), 11);
            wait for 2 ns;
            knock <= '1' when beats(i) = '1' else '0';
            wait for 2 ns;
            clock <= '1';
            wait for 2 ns;
            column(moore_state'image(moore_now), 28);
            write(row, yes_or_no(moore_open));
            writeline(output, row);
            wait for 4 ns;
        end loop;
        clock <= '0';
        wait;
    end process send;
end architecture play;
