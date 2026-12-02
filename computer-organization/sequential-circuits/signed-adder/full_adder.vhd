-- Adds three bits: one bit of each operand and the carry from the bit to the right.
library ieee;
use ieee.std_logic_1164.all;

entity full_adder is
    port (x, y, carry_in : in std_logic;
        sum, carry_out : out std_logic);
end entity full_adder;

architecture dataflow of full_adder is
begin
    sum <= x xor y xor carry_in;
    carry_out <= (x and y) or (carry_in and (x xor y));
end architecture dataflow;
