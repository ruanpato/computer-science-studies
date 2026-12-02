-- Runs the computer with a program until it stops, with the console on standard input and output, and writes
-- what it measured. trace names a file with one line per cycle, for trace_cycles cycles after trace_from;
-- final names a file with the way the program stopped, the registers, the cycles of each kind of instruction
-- and the whole memory.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use work.cpu_types.all;

entity runner is
    generic (image : string := "";
        trace : string := "";
        trace_from : natural := 0;
        trace_cycles : natural := natural'high;
        final : string := "build/final.txt";
        max_cycles : positive := 20_000_000);
end entity runner;

architecture console of runner is
    constant half_period : time := 5 ns;

    signal clock, clear, input_taken, output_valid, stopped, illegal, divided_by_zero : std_logic := '0';
    signal input_character, output_character : word := (others => '0');

    -- How often each opcode and mode ran, and in how many cycles.
    type measure is record
        runs, least, most, total : natural;
    end record measure;
    type measure_table is array (0 to 63) of measure;
begin

    machine : entity work.computer
        generic map (image => image)
        port map (clock, clear, input_character, input_taken, output_character, output_valid,
            stopped, illegal, divided_by_zero);

    drive : process
        alias state is <<signal machine.processor.controller.current : cpu_state>>;
        alias pc is <<signal machine.processor.path.pc : memory_address>>;
        alias ir is <<signal machine.processor.path.ir : word>>;
        alias mar is <<signal machine.processor.path.mar : memory_address>>;
        alias mdr is <<signal machine.processor.path.mdr : word>>;
        alias w is <<signal machine.processor.path.w : word>>;
        alias address is <<signal machine.address : memory_address>>;
        alias memory_read is <<signal machine.memory_read : std_logic>>;
        alias memory_write is <<signal machine.memory_write : std_logic>>;
        alias data_to_memory is <<signal machine.data_to_memory : word>>;
        alias data_from_memory is <<signal machine.data_from_memory : word>>;
        alias words is <<signal machine.ram.words : word_array(0 to memory_words - 1)>>;

        file trace_file, final_file : text;
        variable row, typed : line;
        variable position : natural := 0; -- in the line that was typed
        variable cycles, instructions, started, spent, kind : natural := 0;
        variable measures : measure_table := (others => (0, natural'high, 0, 0));
        variable letter : character;

        -- The next character of standard input, line by line, with the end of each line as LF.
        procedure type_character is
        begin
            loop
                if typed = null then
                    flush(output);
                    if endfile(input) then
                        input_character <= (others => '1');
                        return;
                    end if;
                    readline(input, typed);
                    position := 0;
                end if;
                position := position + 1;
                if position > typed.all'length then
                    deallocate(typed);
                    input_character <= std_logic_vector(to_unsigned(10, word_bits));
                    return;
                end if;
                letter := typed(position);
                if letter /= CR then
                    input_character <= std_logic_vector(to_unsigned(character'pos(letter), word_bits));
                    return;
                end if;
            end loop;
        end procedure type_character;

        procedure close_instruction is
        begin
            if instructions > 0 then
                spent := cycles - started;
                measures(kind).runs := measures(kind).runs + 1;
                measures(kind).least := minimum(measures(kind).least, spent);
                measures(kind).most := maximum(measures(kind).most, spent);
                measures(kind).total := measures(kind).total + spent;
            end if;
        end procedure close_instruction;

        procedure write_trace is
        begin
            write(row, integer'image(cycles) & " " & cpu_state'image(state) & " " & to_hstring("00" & pc) & " "
                & to_hstring(ir) & " " & to_hstring("00" & mar) & " " & to_hstring(mdr) & " " & to_hstring(w) & " "
                & to_hstring("00" & address) & " ");
            if memory_write = '1' then
                write(row, "write " & to_hstring(data_to_memory));
            elsif memory_read = '1' then
                write(row, "read " & to_hstring(data_from_memory));
            else
                write(row, string'("none 0000"));
            end if;
            writeline(trace_file, row);
        end procedure write_trace;

        procedure write_final is
        begin
            file_open(final_file, final, write_mode);
            write(row, string'("stop "));
            if illegal = '1' then
                write(row, string'("illegal"));
            elsif divided_by_zero = '1' then
                write(row, string'("divide"));
            elsif stopped = '1' then
                write(row, string'("halt"));
            else
                write(row, string'("limit"));
            end if;
            writeline(final_file, row);
            write(row, "cycles " & integer'image(cycles));
            writeline(final_file, row);
            write(row, "instructions " & integer'image(instructions));
            writeline(final_file, row);
            write(row, "pc " & to_hstring("00" & pc));
            writeline(final_file, row);
            write(row, "w " & to_hstring(w));
            writeline(final_file, row);
            for i in measures'range loop
                if measures(i).runs > 0 then
                    write(row, "kind " & integer'image(i / 4) & " " & integer'image(i mod 4) & " "
                        & integer'image(measures(i).runs) & " " & integer'image(measures(i).least) & " "
                        & integer'image(measures(i).most) & " " & integer'image(measures(i).total));
                    writeline(final_file, row);
                end if;
            end loop;
            for i in words'range loop
                write(row, "word " & integer'image(i) & " " & to_hstring(words(i)));
                writeline(final_file, row);
            end loop;
            file_close(final_file);
        end procedure write_final;
    begin
        if trace'length > 0 then
            file_open(trace_file, trace, write_mode);
        end if;
        clear <= '1';
        wait for half_period;
        clear <= '0';
        wait for 1 ns;

        while stopped = '0' and cycles < max_cycles loop
            if state = fetch then
                close_instruction;
                instructions := instructions + 1;
                started := cycles;
            elsif state = decode then
                kind := to_integer(unsigned(ir(15 downto 10)));
            end if;
            if input_taken = '1' then
                type_character;
            end if;
            wait for half_period - 1 ns;
            if output_valid = '1' then
                letter := character'val(to_integer(unsigned(output_character(7 downto 0))));
                write(output, "" & letter);
                if letter = LF then
                    flush(output);
                end if;
            end if;
            if trace'length > 0 and cycles >= trace_from and cycles - trace_from < trace_cycles then
                write_trace;
            end if;
            clock <= '1';
            wait for half_period;
            clock <= '0';
            cycles := cycles + 1;
            wait for 1 ns;
        end loop;

        close_instruction;
        flush(output);
        write_final;
        if trace'length > 0 then
            file_close(trace_file);
        end if;
        wait;
    end process drive;

end architecture console;
