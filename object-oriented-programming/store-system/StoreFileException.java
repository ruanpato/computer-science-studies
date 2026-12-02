/** Thrown when a file that should hold a store does not: it says which line is wrong, and why. */
class StoreFileException extends StoreException {
    private static final long serialVersionUID = 1L;
    private final int line;

    public StoreFileException(int line, String problem) {
        super("Line " + line + ": " + problem);
        this.line = line;
    }

    /** The number of the line, from 1. */
    public int line() {
        return line;
    }
}
