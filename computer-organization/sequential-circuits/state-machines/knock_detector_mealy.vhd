-- Opens the snack cupboard when the last four beats were 1101: knock, knock, rest, knock. A Mealy machine:
-- the output depends on the state and on the input, so it answers during the last knock, before the clock
-- edge, and follows the input until then.
library ieee;
use ieee.std_logic_1164.all;
use work.knock_states.all;

entity knock_detector_mealy is
    port (clock, clear : in std_logic;
        knock : in std_logic;
        open_door : out std_logic);
end entity knock_detector_mealy;

architecture state_machine of knock_detector_mealy is
    signal state, next_state : mealy_state;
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
        open_door <= '0';
        case state is
            when nothing => next_state <= one_knock when knock = '1' else nothing;
            when one_knock => next_state <= two_knocks when knock = '1' else nothing;
            when two_knocks => next_state <= two_knocks when knock = '1' else rest;
            when rest =>
                next_state <= one_knock when knock = '1' else nothing;
                open_door <= knock;
        end case;
    end process transitions;

end architecture state_machine;
