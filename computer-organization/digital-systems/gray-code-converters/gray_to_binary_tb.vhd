library ieee;
use ieee.std_logic_1164.all;

entity gray_to_binary_tb is
end entity gray_to_binary_tb;

architecture stimulus of gray_to_binary_tb is
    component gray_to_binary is
        port (
            gray : in std_logic_vector(3 downto 0);
            binary : out std_logic_vector(3 downto 0)
        );
    end component;
    signal gray, binary : std_logic_vector(3 downto 0);
begin
    gray <= "0000",
        "0001" after 10 ns,
        "0010" after 20 ns,
        "0011" after 30 ns,
        "0100" after 40 ns,
        "0101" after 50 ns,
        "0110" after 60 ns,
        "0111" after 70 ns,
        "1000" after 80 ns,
        "1001" after 90 ns,
        "1010" after 100 ns,
        "1011" after 110 ns,
        "1100" after 120 ns,
        "1101" after 130 ns,
        "1110" after 140 ns,
        "1111" after 150 ns;
    converter : gray_to_binary port map (gray, binary);
    check : process
        variable expected : std_logic_vector(3 downto 0);
    begin
        wait on gray;
        wait for 1 ns;
        expected(3) := gray(3);
        for i in 2 downto 0 loop
            expected(i) := expected(i + 1) xor gray(i);
        end loop;
        assert binary = expected
            report "gray " & to_string(gray) & " gave binary " & to_string(binary) severity error;
    end process;

end architecture stimulus;
