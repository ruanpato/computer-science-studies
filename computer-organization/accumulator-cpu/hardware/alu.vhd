-- The operations that take one cycle: the result for LOAD, ADD, SUB, AND, OR and XOR. The adder is the one of
-- the sequential circuits, and a subtraction adds the complement of the operand plus one.
library ieee;
use ieee.std_logic_1164.all;
use work.cpu_types.all;

entity alu is
    port (opcode : in opcode_field;
        w, operand : in word;
        result : out word);
end entity alu;

architecture structural of alu is
    signal subtract : std_logic;
    signal addend, sum : word;
begin
    subtract <= '1' when opcode = op_sub else '0';
    addend <= not operand when subtract = '1' else operand;

    adder : entity work.signed_adder
        generic map (width => word_bits)
        port map (x => w, y => addend, carry_in => subtract, sum => sum, carry_out => open, overflow => open);

    with opcode select result <=
        sum when op_add | op_sub,
        w and operand when op_and,
        w or operand when op_or,
        w xor operand when op_xor,
        operand when others;
end architecture structural;
