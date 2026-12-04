import java.io.Console;
import java.io.IOException;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/** The entry point: the commands of the work, and the two that keep its files up to date. */
public final class Main {
    private Main() {}

    /**
     * Runs a command in the folder of the work.
     *
     * @param args the command, or {@code check} or {@code update} for the files that the program
     *     makes
     * @throws IOException when a file cannot be read or written
     */
    public static void main(String[] args) throws IOException {
        PrintStream out = new PrintStream(System.out, true, StandardCharsets.UTF_8);
        PrintStream err = new PrintStream(System.err, true, StandardCharsets.UTF_8);
        List<String> arguments = new ArrayList<>(List.of(args));
        boolean plain = arguments.remove("--no-color") || !terminal();
        Simulator simulator = new Simulator(Path.of("circuits"));
        try {
            if (arguments.equals(List.of("check")) || arguments.equals(List.of("update"))) {
                files(arguments.get(0).equals("update"), simulator, out);
            } else {
                out.print(new Commands(simulator, new Glyphs(!plain)).run(arguments));
            }
        } catch (IllegalArgumentException | IllegalStateException e) {
            err.println("error: " + e.getMessage());
            System.exit(2);
        }
    }

    private static boolean terminal() {
        String noColor = System.getenv("NO_COLOR");
        Console console = System.console();
        return (noColor == null || noColor.isEmpty()) && console != null && console.isTerminal();
    }

    /**
     * Compares the circuits, the vectors and the READMEs with what the program makes, or writes
     * them.
     */
    private static void files(boolean write, Simulator simulator, PrintStream out)
            throws IOException {
        int different = 0;
        for (Circuit circuit : Circuit.ALL) {
            String drawing = Drawing.of(Design.simplified(circuit));
            different += file(Path.of("circuits", circuit.name() + ".circ"), drawing, write, out);
            different +=
                    file(
                            Path.of("vectors", circuit.name() + ".txt"),
                            Vectors.of(circuit),
                            write,
                            out);
        }
        Documents documents = new Documents(new Commands(simulator, new Glyphs(false)));
        for (String readme : List.of("README.md", "README.pt-BR.md")) {
            Path path = Path.of(readme);
            String text = documents.fill(Files.readString(path), readme.contains("pt-BR"));
            different += file(path, text, write, out);
        }
        if (different > 0 && !write) {
            throw new IllegalStateException(
                    "files that are not what the program makes: "
                            + different
                            + "; sh update.sh writes them");
        }
    }

    private static int file(Path path, String text, boolean write, PrintStream out)
            throws IOException {
        boolean same = Files.exists(path) && Files.readString(path).equals(text);
        if (!same && write) {
            Files.createDirectories(path.toAbsolutePath().getParent());
            Files.writeString(path, text);
        }
        String state = same ? "same" : write ? "written" : "DIFFERENT";
        out.println("%-10s%s".formatted(state, path.toString().replace('\\', '/')));
        return same ? 0 : 1;
    }
}
