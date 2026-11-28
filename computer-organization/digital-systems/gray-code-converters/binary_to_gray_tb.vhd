library ieee;
use ieee.std_logic_1164.all;

entity binary_to_gray_tb is
end entity binary_to_gray_tb;

architecture stimulus of binary_to_gray_tb is
    component binary_to_gray is
        port (
            binary : in std_logic_vector(3 downto 0);
            gray : out std_logic_vector(3 downto 0)
        );
    end component;
    signal binary, gray : std_logic_vector(3 downto 0);
begin
    binary <= "0000",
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
    converter : binary_to_gray port map (binary, gray);
    check : process
    begin
        wait on binary;
        wait for 1 ns;
        assert gray = (binary xor ('0' & binary(3 downto 1)))
            report "binary " & to_string(binary) & " gave gray " & to_string(gray) severity error;
    end process;

end architecture stimulus;
