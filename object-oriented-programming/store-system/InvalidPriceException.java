/** Thrown for a price or deposit that is negative or not a number. */
class InvalidPriceException extends InvalidValueException {
    private static final long serialVersionUID = 1L;

    public InvalidPriceException(String what, double value) {
        super("The " + what + " must be a number of 0 or more, not " + value + ".");
    }
}
