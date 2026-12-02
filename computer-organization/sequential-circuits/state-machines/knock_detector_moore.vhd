-- Opens the snack cupboard when the last four beats were 1101: knock, knock, rest, knock. A Moore machine:
-- the output depends on the state alone, so it changes only after a clock edge and lasts a whole beat.
library ieee;
use ieee.std_logic_1164.all;
use work.knock_states.all;

entity knock_detector_moore is
    port (clock, clear : in std_logic;
        knock : in std_logic;
        open_door : out std_logic);
end entity knock_detector_moore;

architecture state_machine of knock_detector_moore is
    signal state, next_state : moore_state;
begin

    state_register : process (clock, clear)
    begin
        if clear = '1' then
            state <= nothing;
        elsif rising_edge(clock) then
            state <= next_state;
        end if;
    end process state_register;

    transitions : process (all)
    begin
        case state is
            when nothing => next_state <= one_knock when knock = '1' else nothing;
            when one_knock => next_state <= two_knocks when knock = '1' else nothing;
            when two_knocks => next_state <= two_knocks when knock = '1' else rest;
            when rest => next_state <= whole_knock when knock = '1' else nothing;
            when whole_knock => next_state <= two_knocks when knock = '1' else nothing;
        end case;
    end process transitions;

    open_door <= '1' when state = whole_knock else '0';

end architecture state_machine;
