-- The whole computer: the processor, the memory and the devices, which answer at the last 16 addresses. A
-- store at 1008 sends a character to the console; a load from 1009 takes one from it; a load from 1010 reads
-- the random source. The other addresses of the page read as zero, and a store there goes nowhere.
library ieee;
use ieee.std_logic_1164.all;
use work.cpu_types.all;

entity computer is
    generic (image : string := "");
    port (clock, clear : in std_logic;
        input_character : in word; -- the next one, or -1 when there are no more
        input_taken : out std_logic; -- 1 in the cycle that reads it
        output_character : out word;
        output_valid : out std_logic; -- 1 in the cycle that writes it
        stopped, illegal, divided_by_zero : out std_logic);
end entity computer;

architecture structural of computer is
    signal address : memory_address;
    signal memory_read, memory_write, device, ram_write : std_logic;
    signal data_to_memory, data_from_memory, ram_word, random_word : word;
begin

    processor : entity work.cpu
        port map (clock, clear, address, memory_read, memory_write, data_to_memory, data_from_memory,
            stopped, illegal, divided_by_zero);

    device <= '1' when address(address'high downto 4) = device_page else '0';

    ram_write <= memory_write and not device;
    ram : entity work.memory
        generic map (image => image)
        port map (clock, ram_write, address, data_to_memory, ram_word);

    random : entity work.random_source port map (clock, clear, random_word);

    data_from_memory <= ram_word when device = '0' else
        input_character when address = console_in else
        random_word when address = random_number else
        (others => '0');

    input_taken <= '1' when memory_read = '1' and address = console_in else '0';
    output_character <= data_to_memory;
    output_valid <= '1' when memory_write = '1' and address = console_out else '0';

end architecture structural;
