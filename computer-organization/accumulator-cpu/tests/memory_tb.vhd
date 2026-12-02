-- Checks the memory: the first words come from the image, every word can be written and read back, and nothing
-- is written without an edge or without write_enable.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use work.cpu_types.all;

entity memory_tb is
    generic (image : string := "tests/three-words.hex"); -- 1234, ABCD and 0F0F
end entity memory_tb;

architecture exhaustive of memory_tb is
    signal clock, write_enable : std_logic := '0';
    signal address : memory_address := (others => '0');
    signal data_in, data_out : word := (others => '0');
begin
    ram : entity work.memory
        generic map (image => image)
        port map (clock, write_enable, address, data_in, data_out);

    check : process
        procedure tick is
        begin
            wait for 1 ns;
            clock <= '1';
            wait for 1 ns;
            clock <= '0';
            wait for 1 ns;
        end procedure tick;

        procedure expect (place : natural; value : word; what : string) is
        begin
            address <= std_logic_vector(to_unsigned(place, address_bits));
            wait for 1 ns;
            assert data_out = value
                report what & ": word " & integer'image(place) & " is " & to_hstring(data_out) severity error;
        end procedure expect;
    begin
        expect(0, x"1234", "the image");
        expect(1, x"ABCD", "the image");
        expect(2, x"0F0F", "the image");
        expect(3, x"0000", "after the image");
        data_in <= x"FFFF";
        tick;
        expect(3, x"0000", "an edge without write_enable");
        write_enable <= '1';
        wait for 1 ns;
        expect(3, x"0000", "write_enable without an edge");
        for i in 0 to memory_words - 1 loop
            address <= std_logic_vector(to_unsigned(i, address_bits));
            data_in <= std_logic_vector(to_unsigned(i * 61 + 7, word_bits));
            tick;
        end loop;
        write_enable <= '0';
        for i in 0 to memory_words - 1 loop
            expect(i, std_logic_vector(to_unsigned(i * 61 + 7, word_bits)), "after writing every word");
        end loop;
        write(output, "memory: " & integer'image(memory_words) & " words written and read back" & LF);
        wait;
    end process check;
end architecture exhaustive;
