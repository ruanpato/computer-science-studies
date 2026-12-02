import java.io.IOException;
import java.nio.file.InvalidPathException;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Scanner;

/**
 * Asks for the name of a file to write, relative to the folder the program runs in, and turns each
 * way the writing can fail into a message, so that the menus go on.
 */
final class FileQuestion {
    private FileQuestion() {}

    /** Something that writes a file. */
    interface Writing {
        void write(Path file) throws IOException;
    }

    static String name(Scanner in) {
        System.out.print("|   Enter the name of the file: ");
        String name = Input.lineAfterNumber(in);
        System.out.print("|\n\n");
        return name;
    }

    /** Asks for a name and writes the file; {@code what} starts the message when it worked. */
    static void write(Scanner in, String what, Writing writing) {
        String name = name(in);
        try {
            writing.write(path(name));
            System.out.print(Line.done(what + " saved in " + name + ".") + "\n\n\n");
        } catch (InvalidValueException e) {
            System.out.print(Line.problem(e.getMessage()) + "\n|   Nothing was saved.|\n\n\n");
        } catch (IOException e) {
            System.out.print(
                    Line.problem(
                                    "Could not write "
                                            + name
                                            + " ("
                                            + e.getClass().getSimpleName()
                                            + "). Check that its folder exists and can be written to.")
                            + "\n\n\n");
        }
    }

    /**
     * The path with the name typed.
     *
     * @throws InvalidValueException if the name is blank, or the system does not accept it
     */
    static Path path(String name) {
        try {
            return Paths.get(Require.name("name of the file", name));
        } catch (InvalidPathException e) {
            throw new InvalidValueException(name + " is not a file name this system accepts.");
        }
    }
}
