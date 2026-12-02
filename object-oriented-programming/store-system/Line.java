/**
 * One line of a menu, inside its frame: a title, something done or a problem. At a terminal each
 * has a colour; with the NO_COLOR variable set, or when the output or the input is not a terminal,
 * the text is plain.
 */
final class Line {
    private static final boolean COLOURS =
            coloursWanted(System.getenv("NO_COLOR"), System.console() != null);

    private Line() {}

    static String title(String text) {
        return paint(COLOURS, "1;36", text);
    }

    static String done(String text) {
        return paint(COLOURS, "32", text);
    }

    static String problem(String text) {
        return paint(COLOURS, "31", text);
    }

    static boolean coloursWanted(String noColor, boolean terminal) {
        return terminal && (noColor == null || noColor.isEmpty());
    }

    /** The text in its frame, between the escape sequences of the colour when colours are on. */
    static String paint(boolean colours, String colour, String text) {
        String framed = "|   " + text + "|";
        return colours ? "\u001B[" + colour + "m" + framed + "\u001B[0m" : framed;
    }
}
