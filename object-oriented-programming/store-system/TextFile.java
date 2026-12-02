import java.io.BufferedReader;
import java.io.IOException;
import java.io.Writer;
import java.nio.channels.Channels;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.FileSystemException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.List;

/**
 * Text files in UTF-8, whatever the encoding of the system: reading every line, and replacing a
 * file in one step.
 */
final class TextFile {
    private static final String BYTE_ORDER_MARK = "\uFEFF";

    private TextFile() {}

    /**
     * The lines of {@code file}, without the mark that some editors put before the first one.
     *
     * @throws java.nio.charset.CharacterCodingException if the file is not text in UTF-8
     */
    static List<String> read(Path file) throws IOException {
        List<String> lines = new ArrayList<>();
        try (BufferedReader in = Files.newBufferedReader(file, StandardCharsets.UTF_8)) {
            for (String line = in.readLine(); line != null; line = in.readLine()) {
                lines.add(line);
            }
        }
        if (!lines.isEmpty() && lines.get(0).startsWith(BYTE_ORDER_MARK)) {
            lines.set(0, lines.get(0).substring(BYTE_ORDER_MARK.length()));
        }
        return lines;
    }

    /**
     * Makes {@code lines} the content of {@code file}. They go to a second file next to it, with
     * {@code .tmp} after the name, which takes the place of the first one only when it is complete
     * and on the disk. So the file always holds either what it held before or all the new lines,
     * even if the program stops halfway.
     *
     * @throws IOException if the lines cannot be written; then the file is as it was, and the
     *     second file is removed
     */
    static void replace(Path file, List<String> lines) throws IOException {
        Path target = Files.exists(file) ? file.toRealPath() : file.toAbsolutePath();
        if (Files.isDirectory(target)) {
            throw new FileSystemException(file.toString(), null, "it is a folder");
        }
        Path copy = target.resolveSibling(target.getFileName() + ".tmp");
        FileChannel channel =
                FileChannel.open(
                        copy,
                        StandardOpenOption.CREATE,
                        StandardOpenOption.WRITE,
                        StandardOpenOption.TRUNCATE_EXISTING);
        try {
            try (Writer out =
                    Channels.newWriter(channel, StandardCharsets.UTF_8.newEncoder(), -1)) {
                for (String line : lines) {
                    out.write(line);
                    out.write('\n');
                }
                out.flush();
                channel.force(true);
            }
            Files.move(copy, target, StandardCopyOption.ATOMIC_MOVE);
        } catch (IOException e) {
            Files.deleteIfExists(copy);
            throw e;
        }
    }
}
