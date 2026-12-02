-- What the blocks of the computer share: the sizes, the instruction set, the states of the control unit and
-- the signals it sends to the datapath.
library ieee;
use ieee.std_logic_1164.all;

package cpu_types is
    constant word_bits : positive := 16;
    constant address_bits : positive := 10;
    constant memory_words : positive := 2 ** address_bits;

    subtype word is std_logic_vector(word_bits - 1 downto 0);
    subtype memory_address is std_logic_vector(address_bits - 1 downto 0);
    type word_array is array (natural range <>) of word;

    -- An instruction is an opcode (bits 15 to 12), an addressing mode (11 and 10) and an operand (9 to 0).
    subtype opcode_field is std_logic_vector(3 downto 0);
    constant op_halt : opcode_field := x"0";
    constant op_load : opcode_field := x"1";
    constant op_store : opcode_field := x"2";
    constant op_add : opcode_field := x"3";
    constant op_sub : opcode_field := x"4";
    constant op_mul : opcode_field := x"5";
    constant op_div : opcode_field := x"6";
    constant op_rem : opcode_field := x"7";
    constant op_and : opcode_field := x"8";
    constant op_or : opcode_field := x"9";
    constant op_xor : opcode_field := x"A";
    constant op_jump : opcode_field := x"B";
    constant op_jzero : opcode_field := x"C";
    constant op_jneg : opcode_field := x"D";
    constant op_call : opcode_field := x"E";

    subtype mode_field is std_logic_vector(1 downto 0);
    constant mode_immediate : mode_field := "00"; -- the operand is the number
    constant mode_direct : mode_field := "01"; -- the operand is the address of the number
    constant mode_indirect : mode_field := "10"; -- the operand is the address of a word with the address

    -- Addresses that are not memory: the devices take the last 16 words of the address space.
    constant device_page : std_logic_vector(address_bits - 1 downto 4) := "111111";
    constant console_out : memory_address := device_page & x"0"; -- 1008, written
    constant console_in : memory_address := device_page & x"1"; -- 1009, read
    constant random_number : memory_address := device_page & x"2"; -- 1010, read

    type cpu_state is (fetch, decode, read_pointer, read_operand, execute, iterate, write_word, jump,
        save_return, halted, illegal_stop, divide_stop);

    type control_signals is record
        address_from_pc : std_logic; -- the memory address is PC; otherwise MAR
        memory_read, memory_write : std_logic;
        store_pc : std_logic; -- the word to write is PC; otherwise W
        load_ir, load_mdr : std_logic;
        load_mar, mar_from_memory : std_logic; -- MAR takes the word read; otherwise the operand of IR
        load_pc, pc_from_mar, pc_increment : std_logic; -- PC takes PC or MAR, plus one or not
        operand_from_ir : std_logic; -- the operand is the number in IR; otherwise MDR
        load_w, w_from_unit : std_logic; -- W takes the result of the multiplier; otherwise of the ALU
        start_unit : std_logic;
    end record control_signals;
end package cpu_types;
