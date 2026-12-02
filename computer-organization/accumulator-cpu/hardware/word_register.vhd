-- A register of D flip-flops, the ones of the sequential circuits: it takes d on the clock edge when load is 1.
library ieee;
use ieee.std_logic_1164.all;

entity word_register is
    generic (width : positive := 16);
    port (clock, clear, load : in std_logic;
        d : in std_logic_vector(width - 1 downto 0);
        q : out std_logic_vector(width - 1 downto 0));
end entity word_register;

architecture structural of word_register is
begin
    bits : for i in 0 to width - 1 generate
        flip_flop : entity work.d_flip_flop
            port map (clock => clock, clear => clear, enable => load, d => d(i), q => q(i));
    end generate bits;
end architecture structural;
