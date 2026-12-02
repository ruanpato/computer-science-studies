-- Sends a string of bits into the 4-bit shift register, one per clock period of 12 ns.
library ieee;
use ieee.std_logic_1164.all;

entity shift_player is
    generic (bits : string := "10110000");
end entity shift_player;

architecture play of shift_player is
    signal clock, clear, serial_in, q3, q2, q1, q0 : std_logic := '0';
begin
    register_4 : entity work.shift_register
        port map (clock => clock, clear => clear, enable => '1', serial_in => serial_in,
            q(3) => q3, q(2) => q2, q(1) => q1, q(0) => q0);

    clear <= '1', '0' after 1 ns;

    send : process
    begin
        for i in bits'range loop
            serial_in <= '1' when bits(i) = '1' else '0';
            clock <= '0';
            wait for 6 ns;
            clock <= '1';
            wait for 6 ns;
        end loop;
        clock <= '0';
        wait;
    end process send;
end architecture play;
