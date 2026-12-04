import java.util.List;
import java.util.SortedSet;
import java.util.TreeSet;

/**
 * A circuit of this work, as its truth table.
 *
 * @param name the name of the circuit and of its files
 * @param inputs the names of the inputs, the most significant bit first
 * @param outputs the outputs, in the order of the columns of the table
 */
record Circuit(String name, List<String> inputs, List<Function> outputs) {

    /** The raised dots of each letter, from a to z. */
    static final List<String> BRAILLE_LETTERS =
            List.of(
                    "1", "12", "14", "145", "15", "124", "1245", "125", "24", "245", // a to j
                    "13", "123", "134", "1345", "135", "1234", "12345", "1235", "234",
                    "2345", // to t
                    "136", "1236", "2456", "1346", "13456", "1356"); // u to z

    /** The segments that draw each digit, from 0 to 9. */
    static final List<String> DIGIT_SEGMENTS =
            List.of(
                    "abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg",
                    "abcdfg");

    static final List<Circuit> ALL = List.of(majority(), braille(), sevenSegment());

    /** The name of the circuit inside its file: the simulator takes no hyphen in one. */
    String simulatorName() {
        return name.replace('-', '_');
    }

    int rows() {
        return 1 << inputs.size();
    }

    Function output(String output) {
        return outputs.stream()
                .filter(function -> function.name().equals(output))
                .findFirst()
                .orElseThrow(() ->
                        new IllegalArgumentException(
                                "the circuit %s has no output %s; it has %s"
                                        .formatted(name, output, outputNames())));
    }

    /** The circuit that has to give 0 in the rows that do not matter. */
    Circuit withZeros() {
        return new Circuit(
                name,
                inputs,
                outputs.stream()
                        .map(output -> new Function(output.name(), output.ones(), new TreeSet<>()))
                        .toList());
    }

    /** What the table asks of every output in a row, with x where either value will do. */
    String asked(int row) {
        StringBuilder values = new StringBuilder();
        outputs.forEach(output -> values.append(output.asked(row)));
        return values.toString();
    }

    List<String> outputNames() {
        return outputs.stream().map(Function::name).toList();
    }

    static Circuit named(String name) {
        return ALL.stream()
                .filter(circuit -> circuit.name().equals(name))
                .findFirst()
                .orElseThrow(() ->
                        new IllegalArgumentException(
                                "there is no circuit %s; there are %s"
                                        .formatted(
                                                name, ALL.stream().map(Circuit::name).toList())));
    }

    /** 1 when at least two of the three inputs are 1. */
    private static Circuit majority() {
        SortedSet<Integer> ones = new TreeSet<>();
        for (int row = 0; row < 8; row++) {
            if (Integer.bitCount(row) >= 2) {
                ones.add(row);
            }
        }
        Function vote = new Function("m", ones, new TreeSet<>());
        return new Circuit("majority", List.of("a", "b", "c"), List.of(vote));
    }

    /**
     * The five low bits of an ASCII letter or space, named as in RFC 20, to the six dots of a
     * braille cell. Row 0 is the space, rows 1 to 26 are the letters, and rows 27 to 31 do not
     * matter.
     */
    private static Circuit braille() {
        List<Function> dots =
                "123456"
                        .chars()
                        .mapToObj(dot ->
                                symbol("dot" + (char) dot, (char) dot, BRAILLE_LETTERS, 1, 32))
                        .toList();
        return new Circuit("braille", List.of("b5", "b4", "b3", "b2", "b1"), dots);
    }

    /** A decimal digit in four bits to the seven segments of a display; 10 to 15 do not matter. */
    private static Circuit sevenSegment() {
        List<Function> segments =
                "abcdefg"
                        .chars()
                        .mapToObj(name ->
                                symbol("" + (char) name, (char) name, DIGIT_SEGMENTS, 0, 16))
                        .toList();
        return new Circuit("seven-segment", List.of("d3", "d2", "d1", "d0"), segments);
    }

    /**
     * The output that is 1 in the rows whose symbol has a mark; rows after the last do not matter.
     */
    private static Function symbol(
            String name, char mark, List<String> symbols, int firstRow, int rows) {
        SortedSet<Integer> ones = new TreeSet<>();
        SortedSet<Integer> dontCares = new TreeSet<>();
        for (int row = firstRow; row < rows; row++) {
            if (row - firstRow >= symbols.size()) {
                dontCares.add(row);
            } else if (symbols.get(row - firstRow).indexOf(mark) >= 0) {
                ones.add(row);
            }
        }
        return new Function(name, ones, dontCares);
    }
}
