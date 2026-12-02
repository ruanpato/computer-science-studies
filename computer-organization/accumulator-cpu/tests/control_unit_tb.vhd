-- Checks the control unit alone: for every opcode and mode, and for both answers of each fact it asks the
-- datapath for, the states it goes through, the signals it sends in each one, and how it stops.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use work.cpu_types.all;

entity control_unit_tb is
end entity control_unit_tb;

architecture exhaustive of control_unit_tb is
    signal clock, clear : std_logic := '0';
    signal opcode : opcode_field := op_halt;
    signal mode : mode_field := "00";
    signal w_zero, w_negative, operand_zero : std_logic := '0';
    signal unit_done : std_logic := '1';
    signal control : control_signals;
    signal state : cpu_state;
    signal stopped, illegal, divided_by_zero : std_logic;
begin
    unit : entity work.control_unit
        port map (clock, clear, opcode, mode, w_zero, w_negative, operand_zero, unit_done, control, state,
            stopped, illegal, divided_by_zero);

    check : process
        variable instructions : natural := 0;

        procedure tick is
        begin
            clock <= '1';
            wait for 5 ns;
            clock <= '0';
            wait for 5 ns;
        end procedure tick;

        -- The signals of each state, written again from what the state is for.
        impure function signals_of (now : cpu_state) return control_signals is
            variable expected : control_signals := (others => '0');
        begin
            case now is
                when fetch =>
                    expected.address_from_pc := '1';
                    expected.memory_read := '1';
                    expected.load_ir := '1';
                    expected.load_pc := '1';
                    expected.pc_increment := '1';
                when decode => expected.load_mar := '1';
                when read_pointer =>
                    expected.memory_read := '1';
                    expected.load_mar := '1';
                    expected.mar_from_memory := '1';
                when read_operand =>
                    expected.memory_read := '1';
                    expected.load_mdr := '1';
                when execute =>
                    expected.operand_from_ir := '1' when mode = mode_immediate else '0';
                    if opcode = op_mul then
                        expected.start_unit := '1';
                    elsif opcode = op_div or opcode = op_rem then
                        expected.start_unit := not operand_zero;
                    else
                        expected.load_w := '1';
                    end if;
                when iterate =>
                    expected.w_from_unit := '1';
                    expected.load_w := unit_done;
                when write_word => expected.memory_write := '1';
                when jump =>
                    expected.load_pc := '1';
                    expected.pc_from_mar := '1';
                when save_return =>
                    expected.memory_write := '1';
                    expected.store_pc := '1';
                    expected.load_pc := '1';
                    expected.pc_from_mar := '1';
                    expected.pc_increment := '1';
                when others => null;
            end case;
            return expected;
        end function signals_of;

        impure function where_it_is return string is
        begin
            return "opcode " & to_hstring(opcode) & ", mode " & to_string(mode) & ", state " & cpu_state'image(state);
        end function where_it_is;

        -- The unit must be in this state, with its signals, before the edge that this procedure gives.
        procedure pass (expected : cpu_state) is
        begin
            wait for 1 ns;
            assert state = expected report where_it_is & " and not " & cpu_state'image(expected) severity error;
            assert control = signals_of(expected) report where_it_is & ": wrong signals" severity error;
            assert stopped = '0' and illegal = '0' and divided_by_zero = '0'
                report where_it_is & ": it says that it stopped" severity error;
            tick;
        end procedure pass;

        -- The unit must stay in this state, and do nothing, until a clear.
        procedure expect_stop (expected : cpu_state) is
        begin
            for i in 1 to 3 loop
                wait for 1 ns;
                assert state = expected report where_it_is & " and not " & cpu_state'image(expected) severity error;
                assert control = signals_of(expected) report where_it_is & ": it still does something" severity error;
                assert stopped = '1' and (illegal = '1') = (expected = illegal_stop)
                    and (divided_by_zero = '1') = (expected = divide_stop)
                    report where_it_is & ": wrong reason for stopping" severity error;
                tick;
            end loop;
            clear <= '1';
            wait for 1 ns;
            clear <= '0';
            wait for 1 ns;
        end procedure expect_stop;

        procedure run_instruction is
            variable has_address, taken, iterates : boolean;
        begin
            instructions := instructions + 1;
            pass(fetch);
            pass(decode);
            has_address := opcode = op_store or opcode = op_jump or opcode = op_jzero or opcode = op_jneg
                or opcode = op_call;
            iterates := opcode = op_mul or opcode = op_div or opcode = op_rem;
            taken := opcode = op_jump or (opcode = op_jzero and w_zero = '1') or (opcode = op_jneg and w_negative = '1');
            if opcode = op_halt then
                expect_stop(halted);
                return;
            elsif opcode = x"F" or mode = "11" or (mode = mode_immediate and has_address) then
                expect_stop(illegal_stop);
                return;
            elsif (opcode = op_jzero or opcode = op_jneg) and not taken then
                return;
            end if;
            if mode = mode_indirect then
                pass(read_pointer);
            end if;
            if opcode = op_store then
                pass(write_word);
            elsif taken then
                pass(jump);
            elsif opcode = op_call then
                pass(save_return);
            else
                if mode /= mode_immediate then
                    pass(read_operand);
                end if;
                pass(execute);
                if iterates and opcode /= op_mul and operand_zero = '1' then
                    expect_stop(divide_stop);
                elsif iterates then
                    unit_done <= '0';
                    pass(iterate);
                    pass(iterate);
                    unit_done <= '1';
                    pass(iterate);
                end if;
            end if;
        end procedure run_instruction;
    begin
        clear <= '1';
        wait for 1 ns;
        clear <= '0';
        for facts in 0 to 7 loop
            (w_zero, w_negative, operand_zero) <= std_logic_vector(to_unsigned(facts, 3));
            for word_start in 0 to 63 loop
                (opcode, mode) <= std_logic_vector(to_unsigned(word_start, 6));
                run_instruction;
            end loop;
        end loop;
        wait for 1 ns;
        assert state = fetch report "the last instruction did not go back to fetch" severity error;
        write(output, "control_unit: " & integer'image(instructions) & " instructions checked" & LF);
        wait;
    end process check;
end architecture exhaustive;
