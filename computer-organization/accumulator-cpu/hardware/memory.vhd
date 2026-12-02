-- The memory: 1024 words of 16 bits, for instructions and data alike. Reading takes no clock edge, writing
-- happens on the edge. image names a file with the first words, one hexadecimal number per line; the rest
-- starts at zero.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use work.cpu_types.all;

entity memory is
    generic (image : string := "");
    port (clock, write_enable : in std_logic;
        address : in memory_address;
        data_in : in word;
        data_out : out word);
end entity memory;

architecture behaviour of memory is

    impure function first_words return word_array is
        variable contents : word_array(0 to memory_words - 1) := (others => (others => '0'));
        file source : text;
        variable row : line;
        variable next_address : natural := 0;
    begin
        if image'length > 0 then
            file_open(source, image, read_mode);
            while not endfile(source) loop
                readline(source, row);
                hread(row, contents(next_address));
                next_address := next_address + 1;
            end loop;
            file_close(source);
        end if;
        return contents;
    end function first_words;

    signal words : word_array(0 to memory_words - 1) := first_words;
begin

    write_word : process (clock)
    begin
        if rising_edge(clock) then
            if write_enable = '1' then
                words(to_integer(unsigned(address))) <= data_in;
            end if;
        end if;
    end process write_word;

    data_out <= words(to_integer(unsigned(address)));

end architecture behaviour;
