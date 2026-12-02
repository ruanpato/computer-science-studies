-- Checks the datapath alone, with the testbench in the place of the control unit and of the memory: each control
-- signal must load its register from the right place, and nothing else may change.
library ieee;
use ieee.std_logic_1164.all;
use std.textio.all;
use work.cpu_types.all;

entity datapath_tb is
end entity datapath_tb;

architecture directed of datapath_tb is
    constant idle : control_signals := (others => '0');
    signal clock, clear : std_logic := '0';
    signal control : control_signals := idle;
    signal opcode : opcode_field;
    signal mode : mode_field;
    signal w_zero, w_negative, operand_zero, unit_done : std_logic;
    signal address : memory_address;
    signal data_to_memory, data_from_memory : word := (others => '0');
begin
    path : entity work.datapath
        port map (clock, clear, control, opcode, mode, w_zero, w_negative, operand_zero, unit_done, address,
            data_to_memory, data_from_memory);

    check : process
        alias pc is <<signal path.pc : memory_address>>;
        alias ir is <<signal path.ir : word>>;
        alias mar is <<signal path.mar : memory_address>>;
        alias mdr is <<signal path.mdr : word>>;
        alias w is <<signal path.w : word>>;
        variable checked : natural := 0;

        procedure tick (signals : control_signals; memory_word : word := x"0000") is
        begin
            control <= signals;
            data_from_memory <= memory_word;
            wait for 5 ns;
            clock <= '1';
            wait for 5 ns;
            clock <= '0';
            control <= idle;
            wait for 1 ns;
        end procedure tick;

        procedure expect (what : string; new_pc : memory_address; new_ir : word; new_mar : memory_address;
            new_mdr, new_w : word) is
        begin
            assert pc = new_pc and ir = new_ir and mar = new_mar and mdr = new_mdr and w = new_w
                report what & ": PC " & to_hstring("00" & pc) & ", IR " & to_hstring(ir) & ", MAR " & to_hstring("00" & mar)
                & ", MDR " & to_hstring(mdr) & ", W " & to_hstring(w) severity error;
            checked := checked + 1;
        end procedure expect;

        procedure expect_bit (what : string; value, expected : std_logic) is
        begin
            assert value = expected report what & " is " & to_string(value) severity error;
            checked := checked + 1;
        end procedure expect_bit;

        variable signals : control_signals;
    begin
        clear <= '1';
        wait for 1 ns;
        clear <= '0';
        wait for 1 ns;
        expect("after clear", "00" & x"00", x"0000", "00" & x"00", x"0000", x"0000");
        expect_bit("w_zero with W = 0", w_zero, '1');

        tick(idle, x"FFFF");
        expect("an edge without signals", "00" & x"00", x"0000", "00" & x"00", x"0000", x"0000");

        -- LOAD #-3: the word enters IR, PC goes on, and the number has its sign extended.
        tick((load_ir | load_pc | pc_increment | address_from_pc => '1', others => '0'), x"13FD");
        expect("fetch", "00" & x"01", x"13FD", "00" & x"00", x"0000", x"0000");
        assert opcode = op_load and mode = mode_immediate report "the fields of IR are wrong" severity error;
        tick((load_w | operand_from_ir => '1', others => '0'));
        expect("LOAD #-3", "00" & x"01", x"13FD", "00" & x"00", x"0000", x"FFFD");
        expect_bit("w_negative with W = -3", w_negative, '1');
        expect_bit("w_zero with W = -3", w_zero, '0');

        -- ADD 5: the address goes from IR to MAR, the word to MDR, and the sum to W.
        tick((load_ir | load_pc | pc_increment | address_from_pc => '1', others => '0'), x"3405");
        tick((load_mar => '1', others => '0'), x"0777");
        expect("the address of IR in MAR", "00" & x"02", x"3405", "00" & x"05", x"0000", x"FFFD");
        assert address = "00" & x"05" report "the address is not the one in MAR" severity error;
        tick((load_mdr => '1', others => '0'), x"0010");
        expect("the word in MDR", "00" & x"02", x"3405", "00" & x"05", x"0010", x"FFFD");
        tick((load_w => '1', others => '0'));
        expect("-3 + 16", "00" & x"02", x"3405", "00" & x"05", x"0010", x"000D");

        -- A pointer: MAR takes the low ten bits of the word read.
        tick((load_mar | mar_from_memory => '1', others => '0'), x"FE34");
        expect("the pointer in MAR", "00" & x"02", x"3405", "10" & x"34", x"0010", x"000D");

        -- What goes to memory is W, or PC for a call; and PC takes MAR, with or without one more.
        assert data_to_memory = x"000D" report "the word to write is not W" severity error;
        signals := (store_pc | address_from_pc => '1', others => '0');
        control <= signals;
        wait for 1 ns;
        assert data_to_memory = x"0002" and address = "00" & x"02" report "the word to write is not PC" severity error;
        tick((load_pc | pc_from_mar | pc_increment => '1', others => '0'));
        expect("a call", "10" & x"35", x"3405", "10" & x"34", x"0010", x"000D");
        tick((load_pc | pc_from_mar => '1', others => '0'));
        expect("a jump", "10" & x"34", x"3405", "10" & x"34", x"0010", x"000D");

        -- MUL #7 with W = 13, in the iterative unit.
        tick((load_ir => '1', others => '0'), x"5007");
        tick((start_unit | operand_from_ir => '1', others => '0'));
        expect_bit("unit_done after the start", unit_done, '0');
        for i in 1 to 16 loop
            tick((w_from_unit => '1', others => '0'));
        end loop;
        expect_bit("unit_done after 16 edges", unit_done, '1');
        tick((load_w | w_from_unit => '1', others => '0'));
        expect("13 * 7", "10" & x"34", x"5007", "10" & x"34", x"0010", x"005B");

        -- operand_zero looks at the operand that the control chose.
        tick((load_mdr => '1', others => '0'), x"0000");
        expect_bit("operand_zero with MDR = 0", operand_zero, '1');
        control <= (operand_from_ir => '1', others => '0');
        wait for 1 ns;
        expect_bit("operand_zero with 7 in IR", operand_zero, '0');
        write(output, "datapath: " & integer'image(checked) & " situations checked" & LF);
        wait;
    end process check;
end architecture directed;
