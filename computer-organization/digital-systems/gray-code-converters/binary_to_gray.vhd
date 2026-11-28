library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity binary_to_gray is
	port(
	binary :  in  std_logic_vector(3 downto 0);
	gray : out std_logic_vector(3 downto 0)
	);
end entity;

architecture dataflow of binary_to_gray is
begin
	gray(3) <= binary(3);
	gray(2) <= binary(3) xor binary(2);
	gray(1) <= binary(2) xor binary(1);
	gray(0) <= binary(1) xor binary(0);
end architecture;