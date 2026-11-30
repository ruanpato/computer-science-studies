/** Thrown for a name that is missing or blank. */
class InvalidNameException extends InvalidValueException {
    private static final long serialVersionUID = 1L;

    public InvalidNameException(String what) {
        super("The " + what + " cannot be blank.");
    }
}
