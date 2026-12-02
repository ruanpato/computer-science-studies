-- Runs the 3-bit asynchronous counter for nine clock periods of 16 ns, with flip-flops that take 2 ns.
library ieee;
use ieee.std_logic_1164.all;

entity counter_player is
end entity counter_player;

architecture play of counter_player is
    signal clock, clear, q0, q1, q2 : std_logic := '0';
begin
    counter : entity work.ripple_counter
        generic map (delay => 2 ns)
        port map (clock => clock, clear => clear, count(0) => q0, count(1) => q1, count(2) => q2);

    clear <= '1', '0' after 4 ns;

    tick : process
    begin
        for i in 1 to 9 loop
            clock <= '0';
            wait for 8 ns;
            clock <= '1';
            wait for 8 ns;
        end loop;
        clock <= '0';
        wait;
    end process tick;
end architecture play;
