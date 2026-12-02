import java.util.ArrayList;
import java.util.List;

/**
 * The fields of one line of a store file: texts separated by semicolons. A backslash announces the
 * characters that would break the line: {@code \;} is a semicolon, {@code \\} a backslash, {@code
 * \n} and {@code \r} the ends of a line. Any text can be a field and is read back as it was.
 */
final class Fields {
    private static final char SEPARATOR = ';';
    private static final char ESCAPE = '\\';

    private Fields() {}

    static String join(List<String> fields) {
        StringBuilder line = new StringBuilder();
        for (int i = 0; i < fields.size(); i++) {
            if (i > 0) {
                line.append(SEPARATOR);
            }
            for (char c : fields.get(i).toCharArray()) {
                switch (c) {
                    case SEPARATOR:
                    case ESCAPE:
                        line.append(ESCAPE).append(c);
                        break;
                    case '\n':
                        line.append(ESCAPE).append('n');
                        break;
                    case '\r':
                        line.append(ESCAPE).append('r');
                        break;
                    default:
                        line.append(c);
                }
            }
        }
        return line.toString();
    }

    /**
     * The fields of a line; a line has at least one, which may be empty.
     *
     * @throws InvalidValueException if a backslash comes before a character it does not announce,
     *     or at the end of the line
     */
    static List<String> split(String line) {
        List<String> fields = new ArrayList<>();
        StringBuilder field = new StringBuilder();
        for (int i = 0; i < line.length(); i++) {
            char c = line.charAt(i);
            if (c == SEPARATOR) {
                fields.add(field.toString());
                field.setLength(0);
            } else if (c == ESCAPE) {
                i++;
                field.append(escaped(i < line.length() ? line.charAt(i) : ' '));
            } else {
                field.append(c);
            }
        }
        fields.add(field.toString());
        return fields;
    }

    private static char escaped(char c) {
        switch (c) {
            case SEPARATOR:
            case ESCAPE:
                return c;
            case 'n':
                return '\n';
            case 'r':
                return '\r';
            default:
                throw new InvalidValueException(
                        "A backslash goes before ;, \\, n or r only; write \\\\ for a backslash.");
        }
    }
}
