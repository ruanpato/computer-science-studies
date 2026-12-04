-- The five low bits of an ASCII letter or space to the six dots of a braille cell, as simplified sums of
-- products. The bits are numbered as in RFC 20, from b1 to b5.
library ieee;
use ieee.std_logic_1164.all;

entity braille_converter is
    port (
        b : in std_logic_vector(5 downto 1);
        dot : out std_logic_vector(1 to 6)
    );
end entity braille_converter;

architecture gates of braille_converter is
    signal n : std_logic_vector(5 downto 1);  -- the inverted inputs
    signal from_p, upper : std_logic;  -- the two products that more than one dot uses
begin

    n <= not b;
    from_p <= b(5) and n(3) and n(2);
    upper <= b(5) and b(4);

    dot(1) <= upper or (n(5) and b(3)) or from_p or (n(5) and b(2) and b(1)) or (b(4) and n(2) and n(1))
              or (n(4) and b(2) and n(1)) or (n(4) and n(2) and b(1));

    dot(2) <= (b(5) and n(4) and n(3)) or (b(5) and n(4) and n(1)) or (n(4) and b(3) and b(2))
              or (n(5) and b(4) and n(3) and n(2)) or (n(5) and b(4) and n(2) and n(1))
              or (n(5) and n(3) and b(2) and n(1));

    dot(3) <= (b(5) and n(3)) or (b(5) and n(2)) or (b(5) and n(1)) or (b(4) and b(3))
              or (b(4) and b(2) and b(1));

    dot(4) <= from_p or (b(5) and n(2) and n(1)) or (b(4) and n(2) and b(1)) or (n(4) and b(2) and b(1))
              or (n(5) and n(4) and b(3) and n(1)) or (n(5) and b(4) and b(2) and n(1));

    dot(5) <= (b(4) and b(3) and b(2)) or (b(3) and b(2) and b(1)) or (n(5) and n(4) and b(3) and n(2))
              or (n(5) and b(4) and n(3) and n(1)) or (b(5) and b(3) and n(2) and n(1))
              or (b(5) and n(3) and b(2) and n(1)) or (b(5) and n(3) and n(2) and b(1));

    dot(6) <= upper or (b(5) and b(3) and b(2)) or (b(5) and b(3) and b(1));

end architecture gates;
