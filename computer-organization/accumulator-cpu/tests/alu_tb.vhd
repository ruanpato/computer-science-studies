-- Checks each operation of the ALU against integer arithmetic modulo 2 ** 16, or the operators of std_logic, on
-- the numbers at the ends of the range and on 2000 pseudo-random pairs.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use ieee.math_real.all;
use std.textio.all;
use work.cpu_types.all;

entity alu_tb is
end entity alu_tb;

architecture comparison of alu_tb is
    signal opcode : opcode_field := op_load;
    signal w, operand, result : word := (others => '0');
    constant special : word_array := (x"0000", x"0001", x"FFFF", x"7FFF", x"8000", x"8001", x"5555", x"AAAA");
begin
    unit : entity work.alu port map (opcode, w, operand, result);

    check : process
        variable checked : natural := 0;
        variable seed1, seed2 : positive := 16;
        variable draw : real;

        impure function random_word return word is
        begin
            uniform(seed1, seed2, draw);
            return std_logic_vector(to_unsigned(natural(trunc(draw * 65536.0)), word_bits));
        end function random_word;

        procedure expect (operation : opcode_field; value : word) is
        begin
            opcode <= operation;
            wait for 1 ns;
            assert result = value
                report "opcode " & to_hstring(operation) & " of " & to_hstring(w) & " and " & to_hstring(operand)
                & " gave " & to_hstring(result) & " and not " & to_hstring(value) severity error;
            checked := checked + 1;
        end procedure expect;

        procedure expect_all (x, y : word) is
            variable a, b : integer;
        begin
            w <= x;
            operand <= y;
            a := to_integer(unsigned(x));
            b := to_integer(unsigned(y));
            expect(op_load, y);
            expect(op_add, std_logic_vector(to_unsigned((a + b) mod 65536, word_bits)));
            expect(op_sub, std_logic_vector(to_unsigned((a - b) mod 65536, word_bits)));
            expect(op_and, x and y);
            expect(op_or, x or y);
            expect(op_xor, x xor y);
        end procedure expect_all;
    begin
        for i in special'range loop
            for j in special'range loop
                expect_all(special(i), special(j));
            end loop;
        end loop;
        for i in 1 to 2000 loop
            expect_all(random_word, random_word);
        end loop;
        write(output, "alu: " & integer'image(checked) & " results checked" & LF);
        wait;
    end process check;
end architecture comparison;
