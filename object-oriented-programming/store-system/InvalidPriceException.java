/**
 * Thrown for an amount of money, such as a price, a deposit or a salary, that breaks a rule: below
 * 0, too large, or with more than two decimals.
 */
class InvalidPriceException extends InvalidValueException {
    private static final long serialVersionUID = 1L;

    public InvalidPriceException(String what, String rule, String value) {
        super("The " + what + " must be " + rule + ", not " + value + ".");
    }
}
