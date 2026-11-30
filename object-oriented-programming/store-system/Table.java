import java.util.ArrayList;
import java.util.List;

/**
 * Rows of text laid out in columns, each as wide as its widest cell, inside the frame of the menus.
 * The first row is the header; the last column can be aligned to the right, for amounts.
 */
final class Table {
    private final List<String[]> rows = new ArrayList<>();
    private final boolean lastColumnToTheRight;

    Table(boolean lastColumnToTheRight, String... header) {
        this.lastColumnToTheRight = lastColumnToTheRight;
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
                boolean right = lastColumnToTheRight && c == columns - 1;
                String format = "%" + (right ? "" : "-") + widths[c] + "s";
                text.append(String.format(format, row[c]));
                text.append(c == columns - 1 ? "|\n" : "  ");
            }
        }
        return text.toString();
    }
}
