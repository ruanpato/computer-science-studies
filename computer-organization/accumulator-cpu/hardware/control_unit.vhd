-- The control unit: a state machine that takes each instruction through fetch, decode and execute, and says
-- in every state what the datapath does. Most of its outputs depend on the state alone. The ones of decode,
-- execute and iterate also look at the instruction and at the facts that come from the datapath, as a Mealy
-- machine does, which saves a cycle in each case.
library ieee;
use ieee.std_logic_1164.all;
use work.cpu_types.all;

entity control_unit is
    port (clock, clear : in std_logic;
        opcode : in opcode_field;
        mode : in mode_field;
        w_zero, w_negative, operand_zero, unit_done : in std_logic;
        control : out control_signals;
        state : out cpu_state;
        stopped, illegal, divided_by_zero : out std_logic);
end entity control_unit;

architecture state_machine of control_unit is
    constant idle : control_signals := (others => '0');
    signal current, following : cpu_state;

    -- Where an instruction goes once MAR has the address of its operand.
    function state_with_address (operation : opcode_field) return cpu_state is
    begin
        case operation is
            when op_store => return write_word;
            when op_jump | op_jzero | op_jneg => return jump;
            when op_call => return save_return;
            when others => return read_operand;
        end case;
    end function state_with_address;
begin

    state_register : process (clock, clear)
    begin
        if clear = '1' then
            current <= fetch;
        elsif rising_edge(clock) then
            current <= following;
        end if;
    end process state_register;

    transitions : process (all)
    begin
        control <= idle;
        following <= current;
        case current is
            when fetch =>
                control.address_from_pc <= '1';
                control.memory_read <= '1';
                control.load_ir <= '1';
                control.load_pc <= '1';
                control.pc_increment <= '1';
                following <= decode;

            when decode =>
                control.load_mar <= '1';
                if opcode = op_halt then
                    following <= halted;
                elsif opcode = x"F" or mode = "11" then
                    following <= illegal_stop;
                elsif mode = mode_immediate then
                    case opcode is
                        when op_store | op_jump | op_jzero | op_jneg | op_call => following <= illegal_stop;
                        when others => following <= execute;
                    end case;
                elsif (opcode = op_jzero and w_zero = '0') or (opcode = op_jneg and w_negative = '0') then
                    following <= fetch;
                elsif mode = mode_indirect then
                    following <= read_pointer;
                else
                    following <= state_with_address(opcode);
                end if;

            when read_pointer =>
                control.memory_read <= '1';
                control.load_mar <= '1';
                control.mar_from_memory <= '1';
                following <= state_with_address(opcode);

            when read_operand =>
                control.memory_read <= '1';
                control.load_mdr <= '1';
                following <= execute;

            when execute =>
                control.operand_from_ir <= '1' when mode = mode_immediate else '0';
                if opcode = op_mul or opcode = op_div or opcode = op_rem then
                    if opcode /= op_mul and operand_zero = '1' then
                        following <= divide_stop;
                    else
                        control.start_unit <= '1';
                        following <= iterate;
                    end if;
                else
                    control.load_w <= '1';
                    following <= fetch;
                end if;

            when iterate =>
                control.w_from_unit <= '1';
                if unit_done = '1' then
                    control.load_w <= '1';
                    following <= fetch;
                end if;

            when write_word =>
                control.memory_write <= '1';
                following <= fetch;

            when jump =>
                control.load_pc <= '1';
                control.pc_from_mar <= '1';
                following <= fetch;

            when save_return =>
                control.memory_write <= '1';
                control.store_pc <= '1';
                control.load_pc <= '1';
                control.pc_from_mar <= '1';
                control.pc_increment <= '1';
                following <= fetch;

            when halted | illegal_stop | divide_stop => null;
        end case;
    end process transitions;

    state <= current;
    stopped <= '1' when current = halted or current = illegal_stop or current = divide_stop else '0';
    illegal <= '1' when current = illegal_stop else '0';
    divided_by_zero <= '1' when current = divide_stop else '0';

end architecture state_machine;
