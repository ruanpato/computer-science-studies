-- A shift register of D flip-flops that share one clock. On each edge serial_in enters at the top bit,
-- every bit moves one place down, and the bit that was at q(0) leaves.
library ieee;
use ieee.std_logic_1164.all;

entity shift_register is
    generic (width : positive := 4);
    port (clock, clear : in std_logic;
        enable : in std_logic := '1';
        serial_in : in std_logic;
        q : out std_logic_vector(width - 1 downto 0));
end entity shift_register;

architecture structural of shift_register is
    signal chain : std_logic_vector(width downto 0);
begin
    chain(width) <= serial_in;

    stages : for i in 0 to width - 1 generate
        flip_flop : entity work.d_flip_flop
            port map (clock => clock, clear => clear, enable => enable, d => chain(i + 1), q => chain(i));
    end generate stages;

    q <= chain(width - 1 downto 0);
end architecture structural;
