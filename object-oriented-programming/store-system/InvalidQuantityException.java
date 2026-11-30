/** Thrown for a quantity, a stock or a volume below what it may be. */
class InvalidQuantityException extends InvalidValueException {
    private static final long serialVersionUID = 1L;

    public InvalidQuantityException(String what, String rule, Object value) {
        super("The " + what + " must be " + rule + ", not " + value + ".");
    }
}
