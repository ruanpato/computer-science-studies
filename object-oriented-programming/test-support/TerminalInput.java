import java.io.BufferedInputStream;
import java.io.FileDescriptor;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;

/**
 * Runs the main method of a program with standard input handed over one line per read, the way a
 * terminal hands it over.
 *
 * <p>Several programs of this area read the console through more than one {@code Scanner}. At a
 * terminal each read returns one line, so each scanner sees only the lines typed while it reads.
 * From a file or a pipe a read returns as much as the buffer holds, so the first scanner would take
 * every line and the others would find nothing. This class gives the program the terminal
 * behaviour, so that a recorded input file plays the same session that a person typing it would.
 *
 * <p>Usage: {@code java -cp build/<folder>:build/test-support TerminalInput <main class> < input}
 */
public final class TerminalInput {
    private TerminalInput() {}

    public static void main(String[] args) throws Exception {
        System.setIn(
                new LineAtATime(new BufferedInputStream(new FileInputStream(FileDescriptor.in))));
        Method main = Class.forName(args[0]).getDeclaredMethod("main", String[].class);
        main.setAccessible(true);
        try {
            main.invoke(null, (Object) new String[0]);
        } catch (InvocationTargetException e) {
            e.getCause().printStackTrace();
            System.exit(1);
        }
    }

    /** An input stream whose reads stop after the first end of line. */
    private static final class LineAtATime extends InputStream {
        private final InputStream in;

        LineAtATime(InputStream in) {
            this.in = in;
        }

        @Override
        public int read() throws IOException {
            return in.read();
        }

        @Override
        public int read(byte[] buffer, int offset, int length) throws IOException {
            if (length == 0) {
                return 0;
            }
            int count = 0;
            while (count < length) {
                int next = in.read();
                if (next < 0) {
                    return count == 0 ? -1 : count;
                }
                buffer[offset + count++] = (byte) next;
                if (next == '\n') {
                    break;
                }
            }
            return count;
        }

        @Override
        public int available() {
            return 0;
        }
    }
}
