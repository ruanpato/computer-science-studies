import java.util.ArrayList;
import java.util.List;

/**
 * The Karnaugh map of one output, as text. The cells go in the order 00, 01, 11, 10, so neighbours
 * differ in one input. The last two inputs choose the column and the two before them the row; with
 * five inputs there is one map for each value of the first.
 */
final class KarnaughMap {
    private static final int[] GRAY = {0, 1, 3, 2};

    private final Design design;
    private final Circuit circuit;
    private final Function output;
    private final List<Implicant> groups;

    KarnaughMap(Design design, String output) {
        this.design = design;
        this.circuit = design.circuit();
        this.output = circuit.output(output);
        this.groups = design.sum(output);
    }

    /**
     * The maps, with the letters of the groups in each cell, and then the product of each group.
     */
    String text() {
        int inputs = circuit.inputs().size();
        int rowInputs = Math.min(2, inputs - 2);
        int maps = 1 << (inputs - 2 - rowInputs);
        StringBuilder text = new StringBuilder();
        for (int map = 0; map < maps; map++) {
            if (maps > 1) {
                text.append(circuit.inputs().get(0)).append(" = ").append(map).append('\n');
            }
            append(text, map, rowInputs);
            text.append('\n');
        }
        for (int group = 0; group < groups.size(); group++) {
            Implicant product = groups.get(group);
            text.append(
                    "%c  %-14s %s%n".formatted('A' + group, design.text(product), cells(product)));
        }
        text.append("\n%s = %s%n".formatted(output.name(), design.text(groups)));
        return text.toString().replace("\r\n", "\n");
    }

    private void append(StringBuilder text, int map, int rowInputs) {
        int inputs = circuit.inputs().size();
        String rowNames =
                String.join(" ", circuit.inputs().subList(inputs - 2 - rowInputs, inputs - 2));
        String columnNames = String.join(" ", circuit.inputs().subList(inputs - 2, inputs));
        int width = cellWidth();
        int margin = Math.max(rowNames.length(), rowInputs) + 3;
        List<String> lines = new ArrayList<>();
        lines.add(" ".repeat(margin) + columnNames);
        StringBuilder header = new StringBuilder(pad(rowNames, margin));
        for (int column : GRAY) {
            header.append(pad(bits(column, 2), width));
        }
        lines.add(header.toString());
        for (int index = 0; index < 1 << rowInputs; index++) {
            StringBuilder line = new StringBuilder(pad(bits(GRAY[index], rowInputs), margin));
            for (int column : GRAY) {
                line.append(pad(cell((map << rowInputs | GRAY[index]) << 2 | column), width));
            }
            lines.add(line.toString());
        }
        lines.forEach(line -> text.append(line.stripTrailing()).append('\n'));
    }

    /** What the table asks in a row and the letters of the groups that take it. */
    private String cell(int row) {
        StringBuilder letters = new StringBuilder();
        for (int group = 0; group < groups.size(); group++) {
            if (groups.get(group).covers(row)) {
                letters.append((char) ('A' + group));
            }
        }
        return (output.asked(row) + " " + letters).strip();
    }

    private int cellWidth() {
        int width = 0;
        for (int row = 0; row < circuit.rows(); row++) {
            width = Math.max(width, cell(row).length());
        }
        return width + 3;
    }

    private String cells(Implicant product) {
        int cells = circuit.rows() >> product.literals();
        return cells == 1 ? "1 cell" : cells + " cells";
    }

    static String bits(int value, int width) {
        StringBuilder bits = new StringBuilder();
        for (int bit = width - 1; bit >= 0; bit--) {
            bits.append(value >> bit & 1);
        }
        return bits.toString();
    }

    private static String pad(String text, int width) {
        return text + " ".repeat(Math.max(0, width - text.length()));
    }
}
