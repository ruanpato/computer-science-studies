-- Gives seven_segment_decoder every row of the vector file of its circuit and checks the outputs.
library ieee;
use ieee.std_logic_1164.all;
use std.textio.all;
use work.vector_files.all;

entity seven_segment_decoder_tb is
    generic (vectors : string);
end entity seven_segment_decoder_tb;

architecture every_row of seven_segment_decoder_tb is
    signal inputs : std_logic_vector(3 downto 0) := (others => '0');
    signal outputs : std_logic_vector(0 to 6);
begin

    circuit : entity work.seven_segment_decoder
        port map (inputs, outputs);

    check : process
        file rows : text open read_mode is vectors;
        variable content : line;
        variable given : std_logic_vector(inputs'range);
        variable expected : std_logic_vector(outputs'range);
        variable checked : natural := 0;
    begin
        next_line(rows, content);  -- the names of the columns
        while not endfile(rows) loop
            next_line(rows, content);
            next_bits(content, given);
            next_bits(content, expected);
            inputs <= given;
            wait for 1 ns;
            assert outputs ?= expected
                report to_string(given) & " gave " & to_string(outputs) & ", not " & to_string(expected)
                severity error;
            checked := checked + 1;
        end loop;
        assert checked = 2 ** inputs'length
            report "only " & integer'image(checked) & " rows in the vector file"
            severity error;
        report integer'image(checked) & " rows checked";
        wait;
    end process check;

end architecture every_row;
