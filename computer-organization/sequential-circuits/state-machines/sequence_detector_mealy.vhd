-- A Mealy machine that finds any pattern of bits: found is 1 as soon as the last bit of the pattern is at
-- the input, before the clock edge. It has one state fewer than the Moore machine: from a whole match it
-- goes straight to the longest prefix that the match ends with. Matches may overlap.
library ieee;
use ieee.std_logic_1164.all;
use work.pattern_progress.all;

entity sequence_detector_mealy is
    generic (pattern : std_logic_vector := "1101");
    port (clock, clear : in std_logic;
        input_bit : in std_logic;
        found : out std_logic);
end entity sequence_detector_mealy;

architecture state_machine of sequence_detector_mealy is

    -- The longest prefix of the pattern, other than the pattern itself, that is also its end.
    function longest_border return natural is
        constant p : std_logic_vector(1 to pattern'length) := pattern;
        variable longest : natural := 0;
    begin
        for length in 1 to p'length - 1 loop
            if p(1 to length) = p(p'length + 1 - length to p'length) then
                longest := length;
            end if;
        end loop;
        return longest;
    end function longest_border;

    constant table : count_table(0 to pattern'length, 0 to 1) := transition_table(pattern);
    constant after_match : natural := longest_border;
    signal matched : natural range 0 to pattern'length - 1;
    signal reached : natural range 0 to pattern'length;
begin

    reached <= table(matched, 1) when input_bit = '1' else table(matched, 0);
    found <= '1' when reached = pattern'length else '0';

    state_register : process (clock, clear)
    begin
        if clear = '1' then
            matched <= 0;
        elsif rising_edge(clock) then
            matched <= after_match when reached = pattern'length else reached;
        end if;
    end process state_register;

end architecture state_machine;
