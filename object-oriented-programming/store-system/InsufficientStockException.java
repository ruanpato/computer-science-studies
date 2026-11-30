/** Thrown when a sale asks for more units than the stock holds. Nothing is sold. */
class InsufficientStockException extends StoreException {
    private static final long serialVersionUID = 1L;
    private final int available;
    private final int requested;

    public InsufficientStockException(String name, int available, int requested) {
        super("Only " + available + " of " + name + " in stock, and " + requested + " requested.");
        this.available = available;
        this.requested = requested;
    }

    public int available() {
        return available;
    }

    public int requested() {
        return requested;
    }
}
