-- The registers of the processor and the paths between them. It decides nothing: in each cycle the control
-- unit says which registers load and where each value comes from, and the datapath answers with what the
-- decisions need, the fields of the instruction and four facts about the numbers.
library ieee;
use ieee.std_logic_1164.all;
use work.cpu_types.all;

entity datapath is
    port (clock, clear : in std_logic;
        control : in control_signals;
        opcode : out opcode_field;
        mode : out mode_field;
        w_zero, w_negative, operand_zero, unit_done : out std_logic;
        address : out memory_address;
        data_to_memory : out word;
        data_from_memory : in word);
end entity datapath;

architecture structural of datapath is
    signal pc, pc_base, pc_next, mar, mar_next : memory_address;
    signal ir, mdr, w, w_next, operand, alu_result, unit_result : word;
    constant no_offset : memory_address := (others => '0');
    constant zero : word := (others => '0');
begin

    -- PC: the next instruction, the address in MAR, or the word after it.
    pc_base <= mar when control.pc_from_mar = '1' else pc;
    pc_adder : entity work.signed_adder
        generic map (width => address_bits)
        port map (x => pc_base, y => no_offset, carry_in => control.pc_increment, sum => pc_next,
            carry_out => open, overflow => open);
    program_counter : entity work.word_register
        generic map (width => address_bits)
        port map (clock => clock, clear => clear, load => control.load_pc, d => pc_next, q => pc);

    instruction_register : entity work.word_register
        port map (clock => clock, clear => clear, load => control.load_ir, d => data_from_memory, q => ir);
    opcode <= ir(15 downto 12);
    mode <= ir(11 downto 10);

    -- The memory interface: MAR holds an address, and MDR the word that was read from it.
    mar_next <= data_from_memory(address_bits - 1 downto 0) when control.mar_from_memory = '1'
        else ir(address_bits - 1 downto 0);
    memory_address_register : entity work.word_register
        generic map (width => address_bits)
        port map (clock => clock, clear => clear, load => control.load_mar, d => mar_next, q => mar);
    memory_data_register : entity work.word_register
        port map (clock => clock, clear => clear, load => control.load_mdr, d => data_from_memory, q => mdr);
    address <= pc when control.address_from_pc = '1' else mar;
    data_to_memory <= (word_bits - 1 downto address_bits => '0') & pc when control.store_pc = '1' else w;

    -- The number in the instruction has ten bits; its sign fills the other six.
    operand <= (word_bits - 1 downto address_bits => ir(address_bits - 1)) & ir(address_bits - 1 downto 0)
        when control.operand_from_ir = '1' else mdr;

    arithmetic : entity work.alu
        port map (opcode => ir(15 downto 12), w => w, operand => operand, result => alu_result);
    iterative_unit : entity work.multiply_divide
        port map (clock => clock, clear => clear, start => control.start_unit, opcode => ir(15 downto 12),
            w => w, operand => operand, done => unit_done, result => unit_result);

    w_next <= unit_result when control.w_from_unit = '1' else alu_result;
    accumulator : entity work.word_register
        port map (clock => clock, clear => clear, load => control.load_w, d => w_next, q => w);

    w_zero <= '1' when w = zero else '0';
    w_negative <= w(w'high);
    operand_zero <= '1' when operand = zero else '0';

end architecture structural;
