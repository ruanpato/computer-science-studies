-- How far a sequence detector is in its pattern. The state of a detector is the number of bits of the
-- pattern that the last inputs match; next_count gives the one that follows it for an input bit, which is
-- the transition function of a finite automaton that looks for the pattern.
library ieee;
use ieee.std_logic_1164.all;

package pattern_progress is
    -- The longest prefix of pattern that ends the bits heard so far, when the first matched bits of the
    -- pattern were the longest one before this bit.
    function next_count (pattern : std_logic_vector; matched : natural; input_bit : std_logic) return natural;

    type count_table is array (natural range <>, natural range <>) of natural;
    -- next_count for every state (rows) and for the inputs 0 and 1 (columns).
    function transition_table (pattern : std_logic_vector) return count_table;
end package pattern_progress;

package body pattern_progress is

    function next_count (pattern : std_logic_vector; matched : natural; input_bit : std_logic) return natural is
        constant p : std_logic_vector(1 to pattern'length) := pattern;
        constant heard : std_logic_vector(1 to matched + 1) := p(1 to matched) & input_bit;
        variable longest : natural := 0;
    begin
        for length in 1 to matched + 1 loop
            if length <= p'length then
                if p(1 to length) = heard(matched + 2 - length to matched + 1) then
                    longest := length;
                end if;
            end if;
        end loop;
        return longest;
    end function next_count;

    function transition_table (pattern : std_logic_vector) return count_table is
        variable table : count_table(0 to pattern'length, 0 to 1);
    begin
        for matched in table'range(1) loop
            table(matched, 0) := next_count(pattern, matched, '0');
            table(matched, 1) := next_count(pattern, matched, '1');
        end loop;
        return table;
    end function transition_table;

end package body pattern_progress;
