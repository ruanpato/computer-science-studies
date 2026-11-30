/**
 * An operation of the store that could not be done, although every value it was given was valid: a
 * name that matches no product, a name already taken, a sale larger than the stock. These are
 * checked exceptions: a method that can throw one says so, and its caller handles or declares it.
 */
abstract class StoreException extends Exception {
    private static final long serialVersionUID = 1L;

    protected StoreException(String message) {
        super(message);
    }
}
