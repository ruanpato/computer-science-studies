import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.SortedSet;
import java.util.StringJoiner;
import java.util.TreeSet;

/**
 * A circuit with one sum of products for each output, in the order of the outputs.
 *
 * @param circuit the circuit, with its truth table
 * @param sums the products of each output
 */
record Design(Circuit circuit, List<List<Implicant>> sums) {

    /** The table read row by row: one product of all the inputs for each 1. */
    static Design fromRows(Circuit circuit) {
        int inputs = circuit.inputs().size();
        return new Design(
                circuit,
                circuit.outputs().stream()
                        .map(Function::ones)
                        .map(ones ->
                                ones.stream().map(row -> Implicant.minterm(row, inputs)).toList())
                        .toList());
    }

    /**
     * A smallest sum for each output. An output with several of them takes the one that leaves the
     * circuit with the fewest gates, because outputs share the products they have in common.
     */
    static Design simplified(Circuit circuit) {
        List<List<List<Implicant>>> choices = new ArrayList<>();
        choices.add(List.of());
        for (Function output : circuit.outputs()) {
            List<List<List<Implicant>>> longer = new ArrayList<>();
            for (List<List<Implicant>> choice : choices) {
                for (List<Implicant> sum : Minimizer.minimal(output, circuit.inputs().size())) {
                    List<List<Implicant>> next = new ArrayList<>(choice);
                    next.add(sum);
                    longer.add(next);
                }
            }
            choices = longer;
        }
        return choices.stream()
                .map(sums -> new Design(circuit, sums))
                .min(
                        Comparator.comparingInt((Design design) -> design.gates(true).total())
                                .thenComparingInt(design -> design.gates(true).gateInputs()))
                .orElseThrow();
    }

    List<Implicant> sum(String output) {
        return sums.get(circuit.outputNames().indexOf(circuit.output(output).name()));
    }

    /** The different products of the circuit, in the order in which the outputs use them. */
    List<Implicant> products() {
        return sums.stream().flatMap(List::stream).distinct().toList();
    }

    /** The outputs of the circuit for one row of the table, as a string of 0 and 1. */
    String evaluate(int row) {
        StringBuilder bits = new StringBuilder();
        for (List<Implicant> sum : sums) {
            bits.append(sum.stream().anyMatch(product -> product.covers(row)) ? '1' : '0');
        }
        return bits.toString();
    }

    /**
     * The literals of a product, as they are written: {@code before + name + after} when inverted.
     */
    private String product(Implicant product, String before, String after, String between) {
        StringJoiner text = new StringJoiner(between);
        int inputs = circuit.inputs().size();
        for (int i = 0; i < inputs; i++) {
            int bit = 1 << (inputs - 1 - i);
            if ((product.mask() & bit) != 0) {
                String input = circuit.inputs().get(i);
                text.add((product.value() & bit) != 0 ? input : before + input + after);
            }
        }
        return text.toString();
    }

    /** A product as plain text, with an apostrophe after an inverted input. */
    String text(Implicant product) {
        return product(product, "", "'", " ");
    }

    /** A product in LaTeX, with a bar over an inverted input. */
    String latex(Implicant product) {
        return product(product, "\\overline{", "}", "\\, ").replaceAll("([a-z])(\\d)", "$1_$2");
    }

    String text(List<Implicant> sum) {
        return String.join(" + ", sum.stream().map(this::text).toList());
    }

    String latex(List<Implicant> sum) {
        return String.join(" + ", sum.stream().map(this::latex).toList());
    }

    /** The inputs that some product takes inverted, by their position. */
    SortedSet<Integer> inverted() {
        SortedSet<Integer> inverted = new TreeSet<>();
        int inputs = circuit.inputs().size();
        for (Implicant product : products()) {
            for (int i = 0; i < inputs; i++) {
                int bit = 1 << (inputs - 1 - i);
                if ((product.mask() & bit) != 0 && (product.value() & bit) == 0) {
                    inverted.add(i);
                }
            }
        }
        return inverted;
    }

    /**
     * The gates of the circuit. A product of one literal needs no AND gate, a sum of one product
     * needs no OR gate, and one NOT gate serves every product that takes its input inverted.
     *
     * @param shared whether a product that several outputs use is built once
     */
    Gates gates(boolean shared) {
        List<Implicant> built = shared ? products() : sums.stream().flatMap(List::stream).toList();
        List<Implicant> ands = built.stream().filter(product -> product.literals() > 1).toList();
        List<List<Implicant>> ors = sums.stream().filter(sum -> sum.size() > 1).toList();
        int gateInputs =
                inverted().size()
                        + ands.stream().mapToInt(Implicant::literals).sum()
                        + ors.stream().mapToInt(List::size).sum();
        return new Gates(inverted().size(), ands.size(), ors.size(), gateInputs);
    }

    /** How many gates of each kind a circuit has, and the inputs of all of them added up. */
    record Gates(int nots, int ands, int ors, int gateInputs) {
        int total() {
            return nots + ands + ors;
        }
    }
}
