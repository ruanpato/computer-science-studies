import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.TimeUnit;

/**
 * Logisim Evolution without its window: it opens the file of a circuit, tries every value of the
 * inputs and prints the truth table. The program is the command {@code logisim}, or the jar in
 * {@code LOGISIM_JAR}.
 */
final class Simulator {
    private static final int SECONDS = 120;

    private final Path folder;
    private final Map<String, List<String>> tables = new HashMap<>();

    /** A simulator of the files {@code <circuit>.circ} of a folder. */
    Simulator(Path folder) {
        this.folder = folder;
    }

    /** The outputs of a circuit for every value of its inputs, as strings of 0 and 1. */
    List<String> outputs(Circuit circuit) {
        return tables.computeIfAbsent(circuit.name(), name -> parse(circuit, table(circuit)));
    }

    /** The table as the simulator prints it. */
    private String table(Circuit circuit) {
        List<String> command = new ArrayList<>();
        String jar = System.getenv("LOGISIM_JAR");
        if (jar == null || jar.isEmpty()) {
            command.add("logisim");
        } else {
            command.addAll(List.of("java", "-Djava.awt.headless=true", "-jar", jar));
        }
        command.addAll(List.of("--tty", "table", "--toplevel-circuit", circuit.simulatorName()));
        command.add(folder.resolve(circuit.name() + ".circ").toString());
        try {
            Path output = Files.createTempFile("logisim", ".txt");
            Path errors = Files.createTempFile("logisim", ".log");
            try {
                run(command, output, errors);
                return Files.readString(output, StandardCharsets.UTF_8);
            } finally {
                Files.deleteIfExists(output);
                Files.deleteIfExists(errors);
            }
        } catch (IOException e) {
            throw new IllegalStateException(
                    "cannot run Logisim Evolution; put it in the PATH as logisim, or name its jar in LOGISIM_JAR",
                    e);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("interrupted while the simulator was running", e);
        }
    }

    private static void run(List<String> command, Path output, Path errors)
            throws IOException, InterruptedException {
        Process process =
                new ProcessBuilder(command)
                        .redirectOutput(output.toFile())
                        .redirectError(errors.toFile())
                        .start();
        process.getOutputStream().close();
        if (!process.waitFor(SECONDS, TimeUnit.SECONDS)) {
            process.destroyForcibly().waitFor();
            throw new IllegalStateException(
                    "the simulator did not finish in " + SECONDS + " seconds");
        }
        if (process.exitValue() != 0) {
            throw new IllegalStateException("the simulator failed:\n" + Files.readString(errors));
        }
    }

    /**
     * Reads a table whose columns are the inputs and then the outputs, in the order of the circuit.
     */
    static List<String> parse(Circuit circuit, String table) {
        List<String> lines =
                table.lines().map(String::strip).filter(line -> !line.isEmpty()).toList();
        List<String> names = new ArrayList<>(circuit.inputs());
        names.addAll(circuit.outputNames());
        if (lines.size() != circuit.rows() + 1
                || !List.of(lines.get(0).split("\\s+")).equals(names)) {
            throw new IllegalStateException(
                    "the simulator did not print the table of %s, but:\n%s"
                            .formatted(circuit.name(), table));
        }
        int inputs = circuit.inputs().size();
        List<String> outputs = new ArrayList<>();
        for (int row = 0; row < circuit.rows(); row++) {
            String bits = lines.get(row + 1).replaceAll("\\s+", "");
            if (!bits.startsWith(KarnaughMap.bits(row, inputs)) || !bits.matches("[01]+")) {
                throw new IllegalStateException(
                        "row %d of %s is %s".formatted(row, circuit.name(), lines.get(row + 1)));
            }
            outputs.add(bits.substring(inputs));
        }
        return outputs;
    }
}
