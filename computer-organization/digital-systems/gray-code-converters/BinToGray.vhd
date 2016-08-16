library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity BinToGray is
	port(
	BIN :  in  std_logic_vector(3 downto 0);
	GRAY : out std_logic_vector(3 downto 0)
	);
end entity;

architecture BinToGray_arch of BinToGray is
begin
	GRAY(3) <= BIN(3);
	GRAY(2) <= BIN(3) xor BIN(2);
	GRAY(1) <= BIN(2) xor BIN(1);
	GRAY(0) <= BIN(1) xor BIN(0);
end architecture;