-- MUL, DIV and REM, one bit per cycle: 16 cycles after start, done is 1 and result holds the answer until the
-- next start. A product is made of shifts and additions, modulo 2 ** 16. A division works on the absolute
-- values, subtracting the divisor where it fits, and puts the signs at the end: the quotient is rounded
-- towards zero and the remainder has the sign of the dividend.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use work.cpu_types.all;

entity multiply_divide is
    port (clock, clear, start : in std_logic;
        opcode : in opcode_field;
        w, operand : in word;
        done : out std_logic;
        result : out word);
end entity multiply_divide;

architecture behaviour of multiply_divide is
    signal steps_left : natural range 0 to word_bits;
    signal multiplying, want_remainder : std_logic;
    signal negative_quotient, negative_remainder : std_logic;
    signal a, b : unsigned(word_bits - 1 downto 0);
    signal total : unsigned(word_bits downto 0); -- the product so far, or the remainder so far
    signal quotient, remainder : unsigned(word_bits - 1 downto 0);

    function magnitude (value : word) return unsigned is
    begin
        if value(value'high) = '1' then
            return unsigned(not value) + 1;
        end if;
        return unsigned(value);
    end function magnitude;
begin

    step : process (clock, clear)
        variable partial : unsigned(word_bits downto 0);
    begin
        if clear = '1' then
            steps_left <= 0;
            multiplying <= '0';
            want_remainder <= '0';
            negative_quotient <= '0';
            negative_remainder <= '0';
            a <= (others => '0');
            b <= (others => '0');
            total <= (others => '0');
        elsif rising_edge(clock) then
            if start = '1' then
                steps_left <= word_bits;
                total <= (others => '0');
                multiplying <= '1' when opcode = op_mul else '0';
                want_remainder <= '1' when opcode = op_rem else '0';
                negative_quotient <= w(w'high) xor operand(operand'high);
                negative_remainder <= w(w'high);
                a <= unsigned(w) when opcode = op_mul else magnitude(w);
                b <= unsigned(operand) when opcode = op_mul else magnitude(operand);
            elsif steps_left > 0 then
                steps_left <= steps_left - 1;
                if multiplying = '1' then
                    -- a doubles and b halves; the odd values of b say which multiples of a to add.
                    if b(0) = '1' then
                        total <= total + a;
                    end if;
                    a <= shift_left(a, 1);
                    b <= shift_right(b, 1);
                else
                    -- The next bit of the dividend comes down, and the bit of the quotient takes its place.
                    partial := total(word_bits - 1 downto 0) & a(word_bits - 1);
                    if partial >= b then
                        total <= partial - b;
                        a <= a(word_bits - 2 downto 0) & '1';
                    else
                        total <= partial;
                        a <= a(word_bits - 2 downto 0) & '0';
                    end if;
                end if;
            end if;
        end if;
    end process step;

    done <= '1' when steps_left = 0 else '0';

    quotient <= (not a) + 1 when negative_quotient = '1' else a;
    remainder <= (not total(word_bits - 1 downto 0)) + 1 when negative_remainder = '1'
        else total(word_bits - 1 downto 0);
    result <= word(total(word_bits - 1 downto 0)) when multiplying = '1' else
        word(remainder) when want_remainder = '1' else
        word(quotient);

end architecture behaviour;
