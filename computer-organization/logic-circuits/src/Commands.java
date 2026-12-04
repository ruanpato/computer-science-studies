import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** The commands of the work. Each one gives its answer as text. */
final class Commands {
    static final String USAGE =
            """
            Two circuits from the truth table to the gates, and a smaller one to warm up.

              circuits                  the circuits, their inputs and their outputs
              table <circuit>           the truth table; x where either value will do
              map <circuit> <output>    the Karnaugh map of an output, with its groups
              sums <circuit>            the simplified expression of each output
              gates <circuit>           the gates before and after the simplification
              write <text>              a text in braille, through the simulated converter
              digits <digits>           digits on the display, through the simulated decoder;
                                        A to F are the inputs 10 to 15, which no digit uses

            An apostrophe after an input means its inverse. Colours go away with --no-color, with
            NO_COLOR, and when the output is not a terminal.
            """;

    private final Simulator simulator;
    private final Glyphs glyphs;

    Commands(Simulator simulator, Glyphs glyphs) {
        this.simulator = simulator;
        this.glyphs = glyphs;
    }

    String run(List<String> arguments) {
        if (arguments.isEmpty() || List.of("help", "--help", "-h").contains(arguments.get(0))) {
            return USAGE;
        }
        List<String> rest = arguments.subList(1, arguments.size());
        return switch (arguments.get(0)) {
            case "circuits" -> circuits();
            case "table" -> table(circuit(rest, 1, "table <circuit>"));
            case "map" -> {
                Circuit circuit = circuit(rest, 2, "map <circuit> <output>");
                yield new KarnaughMap(Design.simplified(circuit), rest.get(1)).text();
            }
            case "sums" -> sums(circuit(rest, 1, "sums <circuit>"));
            case "gates" -> gates(circuit(rest, 1, "gates <circuit>"));
            case "write" -> write(words(rest, "write <text>"));
            case "digits" -> digits(words(rest, "digits <digits>"));
            default ->
                    throw new IllegalArgumentException(
                            "there is no command %s; help lists them".formatted(arguments.get(0)));
        };
    }

    private static Circuit circuit(List<String> rest, int expected, String usage) {
        if (rest.size() != expected) {
            throw new IllegalArgumentException("usage: " + usage);
        }
        return Circuit.named(rest.get(0));
    }

    private static String words(List<String> rest, String usage) {
        String words = String.join(" ", rest);
        if (words.isBlank()) {
            throw new IllegalArgumentException("usage: " + usage);
        }
        return words;
    }

    private static String circuits() {
        StringBuilder text = new StringBuilder();
        for (Circuit circuit : Circuit.ALL) {
            String inputs = String.join(" ", circuit.inputs());
            String outputs = String.join(" ", circuit.outputNames());
            text.append("%-14s in: %-15s out: %s\n".formatted(circuit.name(), inputs, outputs));
        }
        return text.toString();
    }

    private static String table(Circuit circuit) {
        List<String> names = new ArrayList<>(circuit.inputs());
        names.addAll(circuit.outputNames());
        StringBuilder text = new StringBuilder("row  " + String.join(" ", names) + "\n");
        for (int row = 0; row < circuit.rows(); row++) {
            String bits = KarnaughMap.bits(row, circuit.inputs().size()) + circuit.asked(row);
            List<String> cells = new ArrayList<>();
            for (int i = 0; i < names.size(); i++) {
                cells.add(("%" + names.get(i).length() + "s").formatted(bits.charAt(i)));
            }
            text.append("%3d  %s\n".formatted(row, String.join(" ", cells)));
        }
        return text.toString();
    }

    private static String sums(Circuit circuit) {
        Design design = Design.simplified(circuit);
        StringBuilder text = new StringBuilder();
        for (String output : circuit.outputNames()) {
            text.append("%s = %s\n".formatted(output, design.text(design.sum(output))));
        }
        return text.toString();
    }

    private static String gates(Circuit circuit) {
        StringBuilder text =
                new StringBuilder(
                        "%-43s NOT  AND   OR  gates  gate inputs\n".formatted("products"));
        for (GateRow row : GateRow.of(circuit)) {
            Design.Gates gates = row.gates();
            text.append(
                            "%-43s %3d  %3d  %3d"
                                    .formatted(row.name(), gates.nots(), gates.ands(), gates.ors()))
                    .append("  %5d  %11d\n".formatted(gates.total(), gates.gateInputs()));
        }
        return text.toString();
    }

    private String write(String text) {
        text.chars().forEach(character -> Glyphs.row((char) character));
        return glyphs.cells(text, simulator.outputs(Circuit.named("braille")));
    }

    private String digits(String text) {
        List<Integer> values =
                Arrays.stream(text.split(""))
                        .filter(digit -> !digit.isBlank())
                        .map(Commands::digit)
                        .toList();
        return glyphs.digits(values, simulator.outputs(Circuit.named("seven-segment")));
    }

    private static int digit(String digit) {
        if (!digit.matches("[0-9A-Fa-f]")) {
            throw new IllegalArgumentException(
                    "the decoder reads the digits 0 to 9, and A to F as its other inputs, not '%s'"
                            .formatted(digit));
        }
        return Character.digit(digit.charAt(0), 16);
    }
}
