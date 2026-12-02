-- A D flip-flop: on the rising edge of the clock, when enabled, q takes the value of d. clear is
-- asynchronous: it puts q at 0 at once, whatever the clock does. delay is the time from the edge to q;
-- it only exists in simulation, and synthesis ignores it.
library ieee;
use ieee.std_logic_1164.all;

entity d_flip_flop is
    generic (delay : time := 0 ns);
    port (clock, clear : in std_logic;
        enable : in std_logic := '1';
        d : in std_logic;
        q : out std_logic);
end entity d_flip_flop;

architecture behaviour of d_flip_flop is
begin
    store : process (clock, clear)
    begin
        if clear = '1' then
            q <= '0' after delay;
        elsif rising_edge(clock) then
            if enable = '1' then
                q <= d after delay;
            end if;
        end if;
    end process store;
end architecture behaviour;
