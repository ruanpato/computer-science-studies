library IEEE;
use IEEE.STD_LOGIC_1164.ALL;
entity gray_to_binary is
	port (
	gray : in std_logic_vector(3 downto 0);
	binary  : out std_logic_vector(3 downto 0)
	);
end entity;
architecture dataflow of gray_to_binary is
begin
	binary(3) <= gray(3);
	binary(2) <= gray(3) xor gray(2);
	binary(1) <= gray(3) xor gray(2) xor gray(1);
	binary(0) <= gray(3) xor gray(2) xor gray(1) xor gray(0);
end architecture;