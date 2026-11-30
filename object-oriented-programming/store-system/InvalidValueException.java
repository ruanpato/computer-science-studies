/**
 * A value that breaks a rule of the class it was given to, such as a negative amount of money. It
 * is unchecked, like the {@link IllegalArgumentException} it extends: the object is not built, or
 * the operation is not done, and nothing changes.
 */
class InvalidValueException extends IllegalArgumentException {
    private static final long serialVersionUID = 1L;

    public InvalidValueException(String message) {
        super(message);
    }
}
