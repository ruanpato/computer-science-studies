-- The processor: the datapath and the control unit, joined by the control signals one way and by the fields of
-- the instruction and the facts about the numbers the other way.
library ieee;
use ieee.std_logic_1164.all;
use work.cpu_types.all;

entity cpu is
    port (clock, clear : in std_logic;
        address : out memory_address;
        memory_read, memory_write : out std_logic;
        data_to_memory : out word;
        data_from_memory : in word;
        stopped, illegal, divided_by_zero : out std_logic);
end entity cpu;

architecture structural of cpu is
    signal control : control_signals;
    signal state : cpu_state;
    signal opcode : opcode_field;
    signal mode : mode_field;
    signal w_zero, w_negative, operand_zero, unit_done : std_logic;
begin
    path : entity work.datapath
        port map (clock, clear, control, opcode, mode, w_zero, w_negative, operand_zero, unit_done, address,
            data_to_memory, data_from_memory);

    controller : entity work.control_unit
        port map (clock, clear, opcode, mode, w_zero, w_negative, operand_zero, unit_done, control, state,
            stopped, illegal, divided_by_zero);

    memory_read <= control.memory_read;
    memory_write <= control.memory_write;
end architecture structural;
