-- A Moore machine that finds any pattern of bits: found is 1 during the cycle after the last bit of the
-- pattern. The state is the number of bits matched, from 0 to the length of the pattern, and the
-- transitions are computed from the pattern when the design is elaborated. Matches may overlap.
library ieee;
use ieee.std_logic_1164.all;
use work.pattern_progress.all;

entity sequence_detector_moore is
    generic (pattern : std_logic_vector := "1101");
    port (clock, clear : in std_logic;
        input_bit : in std_logic;
        found : out std_logic);
end entity sequence_detector_moore;

architecture state_machine of sequence_detector_moore is
    constant table : count_table(0 to pattern'length, 0 to 1) := transition_table(pattern);
    signal matched : natural range 0 to pattern'length;
begin

    state_register : process (clock, clear)
    begin
        if clear = '1' then
            matched <= 0;
        elsif rising_edge(clock) then
            if input_bit = '1' then
                matched <= table(matched, 1);
            else
                matched <= table(matched, 0);
            end if;
        end if;
    end process state_register;

    found <= '1' when matched = pattern'length else '0';

end architecture state_machine;
