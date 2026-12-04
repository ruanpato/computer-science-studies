import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** The truth tables, the maps, the drawings and the symbols. */
class CircuitTest {
    private static final Pattern WIRE =
            Pattern.compile("<wire from=\"\\((\\d+),(\\d+)\\)\" to=\"\\((\\d+),(\\d+)\\)\"/>");

    private static String dots(char letter) {
        return Circuit.BRAILLE_LETTERS.get(letter - 'a');
    }

    private static String with(String dots, String more) {
        return (dots + more)
                .chars()
                .sorted()
                .mapToObj(dot -> "" + (char) dot)
                .reduce("", String::concat);
    }

    @Test
    @DisplayName(
            "Braille letters follow the pattern of their rows: k to t add dot 3, u to z dots 3 and 6")
    void brailleRows() {
        for (int i = 0; i < 10; i++) {
            assertTrue(dots((char) ('a' + i)).matches("[1245]+"));
            assertEquals(with(dots((char) ('a' + i)), "3"), dots((char) ('k' + i)));
        }
        for (int i = 0; i < 5; i++) {
            assertEquals(with(dots((char) ('a' + i)), "36"), dots("uvxyz".charAt(i)));
        }
        assertEquals(with(dots('j'), "6"), dots('w'));
        assertEquals(26, new HashSet<>(Circuit.BRAILLE_LETTERS).size());
    }

    @Test
    @DisplayName("A letter and its capital are the same row, which is its place in the alphabet")
    void rowOfACharacter() {
        for (int place = 1; place <= 26; place++) {
            assertEquals(place, Glyphs.row((char) ('a' + place - 1)));
            assertEquals(place, Glyphs.row((char) ('A' + place - 1)));
        }
        assertEquals(0, Glyphs.row(' '));
    }

    @Test
    @DisplayName(
            "A character that is neither a letter nor a space is refused, with the letter it looks like")
    void otherCharacters() {
        String exclamation =
                assertThrows(IllegalArgumentException.class, () -> Glyphs.row('!')).getMessage();
        assertTrue(exclamation.contains("the letter a"), exclamation);
        for (char character : "0@[`{\t\u007féÇ".toCharArray()) {
            assertThrows(IllegalArgumentException.class, () -> Glyphs.row(character));
        }
    }

    @Test
    @DisplayName("The ten digits look different, 8 lights everything and 1 only the right side")
    void digits() {
        assertEquals(10, new HashSet<>(Circuit.DIGIT_SEGMENTS).size());
        assertEquals("abcdefg", Circuit.DIGIT_SEGMENTS.get(8));
        assertEquals("bc", Circuit.DIGIT_SEGMENTS.get(1));
        assertEquals("1101101", Circuit.named("seven-segment").asked(2));
        assertEquals("xxxxxxx", Circuit.named("seven-segment").asked(10));
    }

    @Test
    @DisplayName("The cell of w in Unicode is the character of dots 2-4-5-6")
    void unicodeCell() {
        assertEquals('⠺', Glyphs.unicode("010111"));
        assertEquals('⠀', Glyphs.unicode("000000"));
        assertEquals('⠁', Glyphs.unicode(Circuit.named("braille").asked(1)));
    }

    @Test
    @DisplayName(
            "The columns and rows of a map go 00, 01, 11, 10, and each cell has the groups that take it")
    void mapOfTheMajority() {
        assertEquals(
                """
                    b c
                a   00      01      11      10
                0   0       0       1 C     0
                1   0       1 B     1 ABC   1 A

                A  a b            2 cells
                B  a c            2 cells
                C  b c            2 cells

                m = a b + a c + b c
                """,
                new KarnaughMap(Design.simplified(Circuit.named("majority")), "m").text());
    }

    @Test
    @DisplayName("The majority row by row takes 8 gates, and simplified it takes 4")
    void gatesOfTheMajority() {
        Circuit majority = Circuit.named("majority");
        assertEquals(new Design.Gates(3, 4, 1, 3 + 12 + 4), Design.fromRows(majority).gates(true));
        assertEquals(new Design.Gates(0, 3, 1, 6 + 3), Design.simplified(majority).gates(true));
    }

    @Test
    @DisplayName("A display dark from 10 to 15 takes 26 gates, and one that does not care takes 19")
    void priceOfZeros() {
        Circuit display = Circuit.named("seven-segment");
        assertEquals(26, Design.simplified(display.withZeros()).gates(true).total());
        assertEquals(19, Design.simplified(display).gates(true).total());
        assertEquals("0000000", Design.simplified(display.withZeros()).evaluate(10));
    }

    @Test
    @DisplayName(
            "A product is written with a bar over an inverted input, and the number as an index")
    void formulas() {
        Design design = Design.simplified(Circuit.named("seven-segment"));
        assertEquals("d2' + d1 d0 + d1' d0'", design.text(design.sum("b")));
        assertEquals(
                "\\overline{d_2} + d_1\\, d_0 + \\overline{d_1}\\, \\overline{d_0}",
                design.latex(design.sum("b")));
    }

    @Test
    @DisplayName(
            "In the drawings, wires meet only at their ends: they cross, but none lies on another")
    void wiresOnlyMeetAtTheirEnds() {
        for (Circuit circuit : Circuit.ALL) {
            List<int[]> wires = new ArrayList<>();
            Matcher matcher = WIRE.matcher(Drawing.of(Design.simplified(circuit)));
            while (matcher.find()) {
                wires.add(
                        new int[] {
                            Integer.parseInt(matcher.group(1)),
                            Integer.parseInt(matcher.group(2)),
                            Integer.parseInt(matcher.group(3)),
                            Integer.parseInt(matcher.group(4))
                        });
            }
            assertFalse(wires.isEmpty());
            for (int i = 0; i < wires.size(); i++) {
                for (int j = 0; j < wires.size(); j++) {
                    if (i != j) {
                        checkPair(circuit.name(), wires.get(i), wires.get(j));
                    }
                }
            }
        }
    }

    /**
     * No end of a wire may be inside the other, and two wires of one line may not go over each
     * other.
     */
    private static void checkPair(String circuit, int[] wire, int[] other) {
        for (int end = 0; end < 4; end += 2) {
            int x = other[end];
            int y = other[end + 1];
            boolean onWire = x >= wire[0] && x <= wire[2] && y >= wire[1] && y <= wire[3];
            boolean atAnEnd = x == wire[0] && y == wire[1] || x == wire[2] && y == wire[3];
            assertTrue(
                    !onWire || atAnEnd,
                    () -> "%s: a wire ends at (%d,%d), inside another".formatted(circuit, x, y));
        }
        assertFalse(java.util.Arrays.equals(wire, other), circuit + ": the same wire twice");
    }
}
