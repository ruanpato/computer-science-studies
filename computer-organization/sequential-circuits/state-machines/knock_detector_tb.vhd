-- Checks the Moore and the Mealy machine on the 1024 sequences of ten beats against a window with the last
-- four beats. Before each clock edge the Mealy output must already count the beat that is going on, and the
-- Moore output only the beats before it; after the edge the Moore output counts it too.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;

entity knock_detector_tb is
end entity knock_detector_tb;

architecture exhaustive of knock_detector_tb is
    constant beats : positive := 10;

    signal clock, clear, knock : std_logic := '0';
    signal moore_door, mealy_door : std_logic;
begin

    moore : entity work.knock_detector_moore port map (clock, clear, knock, moore_door);
    mealy : entity work.knock_detector_mealy port map (clock, clear, knock, mealy_door);

    check : process
        variable song : std_logic_vector(beats - 1 downto 0);
        variable window : std_logic_vector(3 downto 0);
        variable before, now_open : std_logic;
        variable openings, checked : natural := 0;

        procedure expect (door, value : std_logic; what : string) is
        begin
            assert door = value
                report what & ": the door is " & to_string(door) & " and not " & to_string(value) severity error;
            checked := checked + 1;
        end procedure expect;

        procedure reset is
        begin
            clear <= '1';
            wait for 1 ns;
            clear <= '0';
            wait for 1 ns;
        end procedure reset;

        procedure play (value : std_logic) is
        begin
            knock <= value;
            wait for 5 ns;
            clock <= '1';
            wait for 5 ns;
            clock <= '0';
        end procedure play;
    begin
        for number in 0 to 2 ** beats - 1 loop
            song := std_logic_vector(to_unsigned(number, beats));
            window := "0000";
            before := '0';
            knock <= '0';
            reset;
            for beat in beats - 1 downto 0 loop
                window := window(2 downto 0) & song(beat);
                now_open := '1' when window = "1101" else '0';
                knock <= song(beat);
                wait for 5 ns;
                expect(mealy_door, now_open, "Mealy before the edge of beat " & integer'image(beats - beat)
                    & " of " & to_string(song));
                expect(moore_door, before, "Moore before the edge of beat " & integer'image(beats - beat)
                    & " of " & to_string(song));
                clock <= '1';
                wait for 5 ns;
                expect(moore_door, now_open, "Moore after the edge of beat " & integer'image(beats - beat)
                    & " of " & to_string(song));
                clock <= '0';
                before := now_open;
                openings := openings + 1 when now_open = '1' else openings;
            end loop;
        end loop;

        -- A knock that starts and stops between two edges: no edge sees it, but the Mealy output does.
        reset;
        play('1');
        play('1');
        play('0');
        knock <= '1';
        wait for 1 ns;
        expect(mealy_door, '1', "Mealy during a knock that no edge will see");
        expect(moore_door, '0', "Moore during a knock that no edge will see");
        knock <= '0';
        wait for 1 ns;
        expect(mealy_door, '0', "Mealy after the knock stopped");
        play('0');
        expect(moore_door, '0', "Moore after the edge that saw no knock");

        -- clear between two edges closes the door and forgets what was heard.
        reset;
        play('1');
        play('1');
        play('0');
        play('1');
        expect(moore_door, '1', "Moore after the whole knock");
        reset;
        expect(moore_door, '0', "Moore after clear");
        play('1');
        play('0');
        clear <= '1';
        wait for 1 ns;
        clear <= '0';
        knock <= '1';
        wait for 1 ns;
        expect(mealy_door, '0', "Mealy after clear");

        write(output, "knock detectors: " & integer'image(checked) & " outputs checked, the door opened "
            & integer'image(openings) & " times" & LF);
        wait;
    end process check;

end architecture exhaustive;
