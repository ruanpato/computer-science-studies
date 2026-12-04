import java.util.SortedSet;
import java.util.TreeSet;

/**
 * One output of a truth table.
 *
 * @param name the name of the output
 * @param ones the rows where the output is 1
 * @param dontCares the rows where either value will do
 */
record Function(String name, SortedSet<Integer> ones, SortedSet<Integer> dontCares) {

    /** The rows a group of a Karnaugh map may take: the ones and the rows that do not matter. */
    SortedSet<Integer> allowed() {
        SortedSet<Integer> rows = new TreeSet<>(ones);
        rows.addAll(dontCares);
        return rows;
    }

    /** What the table asks in a row: 0, 1, or x where either will do. */
    char asked(int row) {
        if (dontCares.contains(row)) {
            return 'x';
        }
        return ones.contains(row) ? '1' : '0';
    }
}
