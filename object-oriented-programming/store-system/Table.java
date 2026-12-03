import java.util.ArrayList;
import java.util.List;
import java.util.stream.Stream;

/**
 * Rows of text laid out in columns, each as wide as its widest cell, inside the frame of the menus.
 * The first row is the header; the last columns can be aligned to the right, for numbers.
 */
final class Table {
    private final List<String[]> rows = new ArrayList<>();
    private final int columnsToTheRight;

    Table(int columnsToTheRight, String... header) {
        this.columnsToTheRight = columnsToTheRight;
        rows.add(header);
    }

    Table add(String... cells) {
        if (cells.length != rows.get(0).length) {
            throw new IllegalArgumentException(
                    "a row needs " + rows.get(0).length + " cells, not " + cells.length);
        }
        rows.add(cells);
        return this;
    }

    /** Adds the rows of a stream, in its order. */
    Table addAll(Stream<String[]> newRows) {
        newRows.forEachOrdered(this::add);
        return this;
    }

    @Override
    public String toString() {
        int columns = rows.get(0).length;
        int[] widths = new int[columns];
        for (String[] row : rows) {
            for (int c = 0; c < columns; c++) {
                widths[c] = Math.max(widths[c], row[c].length());
            }
        }
        StringBuilder text = new StringBuilder();
        for (String[] row : rows) {
            text.append("|   ");
            for (int c = 0; c < columns; c++) {
                boolean right = c >= columns - columnsToTheRight;
                String format = "%" + (right ? "" : "-") + widths[c] + "s";
                text.append(String.format(format, row[c]));
                text.append(c == columns - 1 ? "|\n" : "  ");
            }
        }
        return text.toString();
    }
}
