-- Adds two numbers in two's complement with one full adder per bit, each taking the carry of the one before.
-- The sum has the width of the operands; overflow says that the true sum does not fit in it.
library ieee;
use ieee.std_logic_1164.all;

entity signed_adder is
    generic (width : positive := 6);
    port (x, y : in std_logic_vector(width - 1 downto 0);
        carry_in : in std_logic := '0';
        sum : out std_logic_vector(width - 1 downto 0);
        carry_out, overflow : out std_logic);
end entity signed_adder;

architecture structural of signed_adder is
    signal carry : std_logic_vector(width downto 0);
begin
    carry(0) <= carry_in;

    bits : for i in 0 to width - 1 generate
        adder : entity work.full_adder
            port map (x => x(i), y => y(i), carry_in => carry(i), sum => sum(i), carry_out => carry(i + 1));
    end generate bits;

    carry_out <= carry(width);
    overflow <= carry(width) xor carry(width - 1);
end architecture structural;
