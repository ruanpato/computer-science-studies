-- Reads the test vector files of Logisim Evolution: comments after #, a line with the names of the columns,
-- and then one row of bits per line. An x becomes a "don't care", which matches 0 and 1.
library ieee;
use ieee.std_logic_1164.all;
use std.textio.all;

package vector_files is

    -- Reads lines up to the first that is not a comment.
    procedure next_line (file vectors : text; variable content : inout line);

    -- Takes the next bits of a row, without the spaces between them.
    procedure next_bits (variable content : inout line; variable bits : out std_logic_vector);

end package vector_files;

package body vector_files is

    procedure next_line (file vectors : text; variable content : inout line) is
    begin
        loop
            readline(vectors, content);
            exit when content'length > 0 and content(content'left) /= '#';
        end loop;
    end procedure next_line;

    procedure next_bits (variable content : inout line; variable bits : out std_logic_vector) is
        variable symbol : character;
        variable good : boolean;
    begin
        for i in bits'range loop
            loop
                read(content, symbol, good);
                assert good report "a row of the vector file is too short" severity failure;
                exit when symbol /= ' ';
            end loop;
            case symbol is
                when '0' => bits(i) := '0';
                when '1' => bits(i) := '1';
                when 'x' => bits(i) := '-';
                when others => report "unexpected symbol in the vector file: " & symbol severity failure;
            end case;
        end loop;
    end procedure next_bits;

end package body vector_files;
