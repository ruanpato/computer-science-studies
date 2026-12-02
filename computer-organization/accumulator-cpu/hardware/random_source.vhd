-- A number that changes on every clock edge: the shift register of the sequential circuits, 16 bits long, fed
-- by its own bits 0, 2, 3 and 5. It goes through 65535 different values before it repeats. The complement
-- in the feedback lets it start from zero.
library ieee;
use ieee.std_logic_1164.all;
use work.cpu_types.all;

entity random_source is
    port (clock, clear : in std_logic;
        number : out word); -- from 0 to 32767
end entity random_source;

architecture structural of random_source is
    signal q : word;
    signal next_bit : std_logic;
begin
    next_bit <= not (q(0) xor q(2) xor q(3) xor q(5));

    bits : entity work.shift_register
        generic map (width => word_bits)
        port map (clock => clock, clear => clear, enable => '1', serial_in => next_bit, q => q);

    number <= '0' & q(word_bits - 2 downto 0);
end architecture structural;
