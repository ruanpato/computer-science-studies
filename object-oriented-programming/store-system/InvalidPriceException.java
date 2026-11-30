/**
 * Thrown for an amount of money, such as a price, a deposit or a salary, below 0 or not a number.
 */
class InvalidPriceException extends InvalidValueException {
    private static final long serialVersionUID = 1L;

    public InvalidPriceException(String what, double value) {
        super("The " + what + " must be a number of 0 or more, not " + value + ".");
    }
}
