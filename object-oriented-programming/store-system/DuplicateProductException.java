/** Thrown when a product is added under a name that another product of the catalog has. */
class DuplicateProductException extends StoreException {
    private static final long serialVersionUID = 1L;
    private final String name;

    public DuplicateProductException(String name) {
        super("A product named " + name + " is already registered. Choose another name.");
        this.name = name;
    }

    public String name() {
        return name;
    }
}
