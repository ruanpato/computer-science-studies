import java.util.ArrayList;
import java.util.List;

/**
 * The outputs of the two decoders drawn in the terminal: cells of six dots and digits of seven
 * segments.
 */
final class Glyphs {
    private static final int CELLS_PER_LINE = 15;

    private final boolean colour;

    Glyphs(boolean colour) {
        this.colour = colour;
    }

    private String lit(String mark) {
        return colour ? "\u001b[1;31m" + mark + "\u001b[0m" : mark;
    }

    /**
     * The row of the truth table that the converter reads for a character: the five low bits of its
     * code.
     */
    static int row(char character) {
        boolean letter =
                character >= 'a' && character <= 'z' || character >= 'A' && character <= 'Z';
        if (letter || character == ' ') {
            return character & 31;
        }
        char twin = (char) ('`' | character & 31);
        String confusion =
                character > ' ' && character < 127 && twin >= 'a' && twin <= 'z'
                        ? "; it would take it for the letter %c, which has the same five low bits"
                                .formatted(twin)
                        : "";
        throw new IllegalArgumentException(
                "the converter reads the letters a to z and spaces, not '%c'%s"
                        .formatted(character, confusion));
    }

    /**
     * The character of Unicode with the raised dots of a cell: dot n is the bit n - 1 of its code.
     */
    static char unicode(String dots) {
        int code = 0x2800;
        for (int dot = 0; dot < dots.length(); dot++) {
            code |= dots.charAt(dot) - '0' << dot;
        }
        return (char) code;
    }

    /**
     * A text in braille, with the letter of each cell under it, and then in the characters of
     * Unicode.
     */
    String cells(String text, List<String> outputs) {
        List<String> cells = text.chars().mapToObj(c -> outputs.get(row((char) c))).toList();
        StringBuilder drawing = new StringBuilder();
        for (int from = 0; from < text.length(); from += CELLS_PER_LINE) {
            int to = Math.min(text.length(), from + CELLS_PER_LINE);
            for (int line = 0; line < 3; line++) {
                List<String> pieces = new ArrayList<>();
                for (String cell : cells.subList(from, to)) {
                    pieces.add(dot(cell.charAt(line)) + " " + dot(cell.charAt(line + 3)));
                }
                drawing.append(String.join("   ", pieces)).append('\n');
            }
            String letters = String.join("     ", text.substring(from, to).split(""));
            drawing.append(letters.stripTrailing()).append("\n\n");
        }
        cells.forEach(cell -> drawing.append(unicode(cell)));
        return drawing.append('\n').toString();
    }

    private String dot(char output) {
        return output == '1' ? lit("●") : "·";
    }

    /** What the display shows for each value, side by side, with the values under it. */
    String digits(List<Integer> values, List<String> outputs) {
        StringBuilder top = new StringBuilder();
        StringBuilder middle = new StringBuilder();
        StringBuilder bottom = new StringBuilder();
        StringBuilder names = new StringBuilder();
        for (int value : values) {
            String on = outputs.get(value);
            top.append(" ").append(segment(on, 'a', "_")).append("   ");
            middle.append(segment(on, 'f', "|"));
            middle.append(segment(on, 'g', "_")).append(segment(on, 'b', "|")).append("  ");
            bottom.append(segment(on, 'e', "|"));
            bottom.append(segment(on, 'd', "_")).append(segment(on, 'c', "|")).append("  ");
            names.append("%2d   ".formatted(value));
        }
        return String.join(
                "\n",
                top.toString().stripTrailing(),
                middle.toString().stripTrailing(),
                bottom.toString().stripTrailing(),
                names.toString().stripTrailing(),
                "");
    }

    private String segment(String on, char name, String mark) {
        return on.charAt(name - 'a') == '1' ? lit(mark) : " ";
    }
}
