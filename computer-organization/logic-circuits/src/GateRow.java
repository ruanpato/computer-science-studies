import java.util.ArrayList;
import java.util.List;

/**
 * A line of the comparison of gates of a circuit.
 *
 * @param version where the products come from
 * @param shared whether a product that several outputs use is built once
 * @param gates the gates of that version of the circuit
 */
record GateRow(Version version, boolean shared, Design.Gates gates) {

    /** Where the products of a version of a circuit come from. */
    enum Version {
        ROWS("one per row", "um por linha"),
        ZEROS("simplified, with x as 0", "simplificados, com x como 0"),
        SIMPLIFIED("simplified", "simplificados");

        private final String english;
        private final String portuguese;

        Version(String english, String portuguese) {
            this.english = english;
            this.portuguese = portuguese;
        }

        private Design design(Circuit circuit) {
            return switch (this) {
                case ROWS -> Design.fromRows(circuit);
                case ZEROS -> Design.simplified(circuit.withZeros());
                case SIMPLIFIED -> Design.simplified(circuit);
            };
        }
    }

    /** The versions of a circuit that differ: without an x or with one output there are fewer. */
    static List<GateRow> of(Circuit circuit) {
        List<GateRow> rows = new ArrayList<>();
        for (boolean shared :
                circuit.outputs().size() > 1 ? List.of(false, true) : List.of(false)) {
            for (Version version : Version.values()) {
                if (version != Version.ZEROS || !circuit.outputs().get(0).dontCares().isEmpty()) {
                    rows.add(new GateRow(version, shared, version.design(circuit).gates(shared)));
                }
            }
        }
        return rows;
    }

    String name() {
        return version.english + (shared ? "; shared" : "; each output alone");
    }

    String portugueseName() {
        return version.portuguese + (shared ? "; compartilhados" : "; cada saída sozinha");
    }
}
