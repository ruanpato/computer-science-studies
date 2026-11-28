library ieee;
use ieee.std_logic_1164.all;
entity gray_to_binary is
    port (
        gray : in std_logic_vector(3 downto 0);
        binary : out std_logic_vector(3 downto 0)
    );
end entity gray_to_binary;
architecture dataflow of gray_to_binary is
begin
    binary(3) <= gray(3);
    binary(2) <= gray(3) xor gray(2);
    binary(1) <= gray(3) xor gray(2) xor gray(1);
    binary(0) <= gray(3) xor gray(2) xor gray(1) xor gray(0);
end architecture dataflow;
