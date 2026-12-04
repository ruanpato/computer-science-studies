-- A decimal digit to the seven segments of a display, as simplified sums of products. The inputs 10 to 15
-- light whatever the simplification left there.
library ieee;
use ieee.std_logic_1164.all;

entity seven_segment_decoder is
    port (
        d : in std_logic_vector(3 downto 0);
        segment : out std_logic_vector(0 to 6)  -- a, b, c, d, e, f and g
    );
end entity seven_segment_decoder;

architecture gates of seven_segment_decoder is
    signal n : std_logic_vector(3 downto 0);  -- the inverted inputs
    signal p02, p04, p23, p26, p45, p46 : std_logic;  -- products that more than one segment uses
begin

    n <= not d;
    p02 <= n(2) and n(0);
    p04 <= n(1) and n(0);
    p23 <= n(2) and d(1);
    p26 <= d(1) and n(0);
    p45 <= d(2) and n(1);
    p46 <= d(2) and n(0);

    segment(0) <= d(3) or d(1) or (d(2) and d(0)) or p02;
    segment(1) <= n(2) or (d(1) and d(0)) or p04;
    segment(2) <= d(2) or n(1) or d(0);
    segment(3) <= d(3) or p23 or p02 or p26 or (d(2) and n(1) and d(0));
    segment(4) <= p02 or p26;
    segment(5) <= d(3) or p45 or p46 or p04;
    segment(6) <= d(3) or p45 or p23 or p46;

end architecture gates;
