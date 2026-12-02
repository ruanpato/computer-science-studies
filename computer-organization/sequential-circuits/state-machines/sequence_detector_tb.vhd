-- Checks the two parameterised detectors on every pattern from one to five bits, 62 patterns in all. The
-- same 600 pseudo-random bits go to all of them, and each output is compared with a window of the last bits.
-- The pattern 1101 is also compared with the machines written state by state.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use ieee.math_real.all;
use std.textio.all;

entity sequence_detector_tb is
end entity sequence_detector_tb;

architecture all_patterns of sequence_detector_tb is
    constant longest : positive := 5;
    constant bits_sent : positive := 600;

    signal clock, clear, input_bit : std_logic := '0';
    signal window : std_logic_vector(longest - 1 downto 0) := (others => '0');
    signal heard : natural := 0; -- bits sent so far, the one at the input included
    signal before_edge, after_edge : boolean := false; -- each change is an instant at which outputs are checked
    signal moore_door, mealy_door : std_logic;
begin

    moore : entity work.knock_detector_moore port map (clock, clear, input_bit, moore_door);
    mealy : entity work.knock_detector_mealy port map (clock, clear, input_bit, mealy_door);

    lengths : for length in 1 to longest generate
        patterns : for number in 0 to 2 ** length - 1 generate
            constant pattern : std_logic_vector(length - 1 downto 0) := std_logic_vector(to_unsigned(number, length));
            signal moore_found, mealy_found : std_logic;
        begin
            moore_detector : entity work.sequence_detector_moore
                generic map (pattern => pattern)
                port map (clock, clear, input_bit, moore_found);
            mealy_detector : entity work.sequence_detector_mealy
                generic map (pattern => pattern)
                port map (clock, clear, input_bit, mealy_found);

            check : process
                variable expected : std_logic;
            begin
                wait on before_edge, after_edge;
                expected := '1' when heard >= length and window(length - 1 downto 0) = pattern else '0';
                if before_edge'event then
                    assert mealy_found = expected
                        report "Mealy, pattern " & to_string(pattern) & ", bit " & integer'image(heard)
                        & ": found is " & to_string(mealy_found) severity error;
                end if;
                if after_edge'event then
                    assert moore_found = expected
                        report "Moore, pattern " & to_string(pattern) & ", bit " & integer'image(heard)
                        & ": found is " & to_string(moore_found) severity error;
                end if;
                if length = 4 and number = 2#1101# then
                    assert moore_found = moore_door and mealy_found = mealy_door
                        report "the detectors of 1101 and the knock detectors differ at bit " & integer'image(heard)
                        severity error;
                end if;
            end process check;
        end generate patterns;
    end generate lengths;

    send : process
        variable seed1, seed2 : positive := 1101;
        variable draw : real;
        variable next_bit : std_logic;
    begin
        clear <= '1';
        wait for 1 ns;
        clear <= '0';
        for i in 1 to bits_sent loop
            uniform(seed1, seed2, draw);
            next_bit := '1' when draw < 0.5 else '0';
            input_bit <= next_bit;
            window <= window(longest - 2 downto 0) & next_bit;
            heard <= i;
            wait for 4 ns;
            before_edge <= not before_edge;
            wait for 1 ns;
            clock <= '1';
            wait for 4 ns;
            after_edge <= not after_edge;
            wait for 1 ns;
            clock <= '0';
        end loop;
        write(output, "sequence detectors: " & integer'image(2 ** (longest + 1) - 2) & " patterns, "
            & integer'image(bits_sent) & " bits each" & LF);
        wait;
    end process send;

end architecture all_patterns;
