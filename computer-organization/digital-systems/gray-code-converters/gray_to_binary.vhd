library IEEE;
use IEEE.STD_LOGIC_1164.ALL;
entity GrayToBin is
	port (
	GRAY : in std_logic_vector(3 downto 0);
	BIN  : out std_logic_vector(3 downto 0)
	);
end entity;
architecture GrayToBin_arch of GrayToBin is
begin
	BIN(3) <= GRAY(3);
	BIN(2) <= GRAY(3) xor GRAY(2);
	BIN(1) <= GRAY(3) xor GRAY(2) xor GRAY(1);
	BIN(0) <= GRAY(3) xor GRAY(2) xor GRAY(1) xor GRAY(0);
end architecture;