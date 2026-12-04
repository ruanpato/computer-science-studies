import java.util.ArrayList;
import java.util.List;

/** The test vector file of a circuit: its whole truth table, with x where either value will do. */
final class Vectors {
    private Vectors() {}

    static String of(Circuit circuit) {
        StringBuilder text = new StringBuilder();
        text.append(
                "# %s: every row of its truth table; x takes 0 or 1\n".formatted(circuit.name()));
        List<String> names = new ArrayList<>(circuit.inputs());
        names.addAll(circuit.outputNames());
        text.append(String.join(" ", names)).append('\n');
        for (int row = 0; row < circuit.rows(); row++) {
            List<String> cells = new ArrayList<>();
            KarnaughMap.bits(row, circuit.inputs().size())
                    .chars()
                    .forEach(bit -> cells.add("" + (char) bit));
            for (Function output : circuit.outputs()) {
                cells.add("" + output.asked(row));
            }
            text.append(String.join(" ", cells)).append('\n');
        }
        return text.toString();
    }
}
