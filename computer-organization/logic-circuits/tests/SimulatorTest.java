import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/** The circuit files in Logisim Evolution, against the vectors and against the expressions. */
class SimulatorTest {
    private static final Simulator SIMULATOR = new Simulator(Path.of("circuits"));

    /** The lines of a vector file that are not comments, without their spaces. */
    private static List<String> vectors(Circuit circuit) throws IOException {
        return Files.readAllLines(Path.of("vectors", circuit.name() + ".txt")).stream()
                .filter(line -> !line.startsWith("#"))
                .map(line -> line.replace(" ", ""))
                .toList();
    }

    /** Whether the simulated outputs are the ones that the vectors expect; x takes both values. */
    private static boolean agree(Circuit circuit, List<String> outputs) throws IOException {
        List<String> lines = vectors(circuit);
        assertEquals(circuit.rows() + 1, lines.size());
        assertEquals(
                String.join("", circuit.inputs()) + String.join("", circuit.outputNames()),
                lines.get(0));
        boolean same = true;
        for (int row = 0; row < circuit.rows(); row++) {
            String simulated = KarnaughMap.bits(row, circuit.inputs().size()) + outputs.get(row);
            same &= simulated.matches(lines.get(row + 1).replace('x', '.'));
        }
        return same;
    }

    @Test
    @DisplayName("Each circuit file gives every row of its vector file in the simulator")
    void circuitsAgreeWithTheirVectors() throws IOException {
        for (Circuit circuit : Circuit.ALL) {
            assertTrue(agree(circuit, SIMULATOR.outputs(circuit)), circuit.name());
        }
    }

    @Test
    @DisplayName(
            "Each circuit file gives what its expressions give, also in the rows that do not matter")
    void circuitsAgreeWithTheirExpressions() {
        for (Circuit circuit : Circuit.ALL) {
            Design design = Design.simplified(circuit);
            for (int row = 0; row < circuit.rows(); row++) {
                assertEquals(
                        design.evaluate(row),
                        SIMULATOR.outputs(circuit).get(row),
                        circuit.name() + ", row " + row);
            }
        }
    }

    @Test
    @DisplayName("A circuit with one AND gate changed into OR does not pass its vectors")
    void brokenCircuit(@TempDir Path folder) throws IOException {
        Circuit circuit = Circuit.named("majority");
        String file = Files.readString(Path.of("circuits", "majority.circ"));
        Files.writeString(
                folder.resolve("majority.circ"), file.replaceFirst("AND Gate", "OR Gate"));
        assertFalse(agree(circuit, new Simulator(folder).outputs(circuit)));
    }

    @Test
    @DisplayName("A table without all its rows, or with a wire without a value, is refused")
    void badTables() {
        Circuit circuit = Circuit.named("majority");
        String header = "a b c m\n";
        assertThrows(IllegalStateException.class, () -> Simulator.parse(circuit, header));
        StringBuilder floating = new StringBuilder(header);
        for (int row = 0; row < 8; row++) {
            floating.append(String.join(" ", KarnaughMap.bits(row, 3).split(""))).append(" U\n");
        }
        assertThrows(
                IllegalStateException.class, () -> Simulator.parse(circuit, floating.toString()));
    }
}
