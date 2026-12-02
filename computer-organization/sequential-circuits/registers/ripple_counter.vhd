-- An asynchronous counter: only the first flip-flop is driven by the clock, and each of the others by the
-- flip-flop before it, whose fall from 1 to 0 is the carry. Each flip-flop stores its own complement, so it
-- toggles on every edge it sees.
library ieee;
use ieee.std_logic_1164.all;

entity ripple_counter is
    generic (width : positive := 3;
        delay : time := 0 ns);
    port (clock, clear : in std_logic;
        count : out std_logic_vector(width - 1 downto 0));
end entity ripple_counter;

architecture structural of ripple_counter is
    signal q, not_q : std_logic_vector(width - 1 downto 0);
    signal stage_clock : std_logic_vector(width - 1 downto 0);
begin
    not_q <= not q;
    stage_clock(0) <= clock;
    ripple : for i in 1 to width - 1 generate
        stage_clock(i) <= not_q(i - 1);
    end generate ripple;

    stages : for i in 0 to width - 1 generate
        flip_flop : entity work.d_flip_flop
            generic map (delay => delay)
            port map (clock => stage_clock(i), clear => clear, enable => '1', d => not_q(i), q => q(i));
    end generate stages;

    count <= q;
end architecture structural;
