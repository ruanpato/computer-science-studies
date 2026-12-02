-- Checks MUL, DIV and REM against the integers of VHDL, on the numbers at the ends of the range and on 400
-- pseudo-random pairs, and that each answer is ready 16 edges after the one that starts it, and not before.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use ieee.math_real.all;
use std.textio.all;
use work.cpu_types.all;

entity multiply_divide_tb is
end entity multiply_divide_tb;

architecture comparison of multiply_divide_tb is
    signal clock, clear, start, done : std_logic := '0';
    signal opcode : opcode_field := op_mul;
    signal w, operand, result : word := (others => '0');
    type integer_list is array (natural range <>) of integer;
    constant special : integer_list := (0, 1, -1, 2, -2, 3, -7, 10, 181, 255, -256, 32767, -32767, -32768);
begin
    unit : entity work.multiply_divide port map (clock, clear, start, opcode, w, operand, done, result);

    check : process
        variable checked : natural := 0;
        variable seed1, seed2 : positive := 17;

        impure function random_number return integer is
            variable draw, size : real;
        begin
            uniform(seed1, seed2, draw);
            uniform(seed1, seed2, size);
            -- Small numbers as often as large ones, so that quotients other than 0 appear.
            return integer(trunc((draw - 0.5) * 2.0 ** (1.0 + size * 15.0)));
        end function random_number;

        procedure tick is
        begin
            clock <= '1';
            wait for 5 ns;
            clock <= '0';
            wait for 5 ns;
        end procedure tick;

        procedure expect (operation : opcode_field; x, y, value : integer) is
            variable edges : natural := 0;
            variable expected : word;
        begin
            expected := std_logic_vector(to_unsigned(value mod 65536, word_bits));
            opcode <= operation;
            w <= std_logic_vector(to_signed(x, word_bits));
            operand <= std_logic_vector(to_signed(y, word_bits));
            start <= '1';
            wait for 1 ns;
            tick;
            start <= '0';
            -- The unit keeps what it needs, so its inputs may change while it works.
            w <= x"DEAD";
            operand <= x"BEEF";
            wait for 1 ns;
            while done = '0' and edges < 20 loop
                tick;
                edges := edges + 1;
            end loop;
            assert edges = 16 report "done after " & integer'image(edges) & " edges" severity error;
            assert result = expected
                report "opcode " & to_hstring(operation) & " of " & integer'image(x) & " and " & integer'image(y)
                & " gave " & integer'image(to_integer(signed(result))) & " and not "
                & integer'image(to_integer(signed(expected))) severity error;
            checked := checked + 1;
        end procedure expect;

        procedure expect_all (x, y : integer) is
        begin
            expect(op_mul, x, y, x * y);
            if y /= 0 then
                expect(op_div, x, y, x / y);
                expect(op_rem, x, y, x rem y);
            end if;
        end procedure expect_all;
    begin
        clear <= '1';
        wait for 1 ns;
        clear <= '0';
        wait for 1 ns;
        for i in special'range loop
            for j in special'range loop
                expect_all(special(i), special(j));
            end loop;
        end loop;
        for i in 1 to 400 loop
            expect_all(random_number, random_number);
        end loop;
        write(output, "multiply_divide: " & integer'image(checked) & " results checked" & LF);
        wait;
    end process check;
end architecture comparison;
