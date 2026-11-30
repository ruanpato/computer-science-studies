/** Thrown when no product of the catalog has the name given. */
class UnknownProductException extends StoreException {
    private static final long serialVersionUID = 1L;
    private final String name;

    public UnknownProductException(String name) {
        super("No product is named " + name + ". Option 4 lists the products.");
        this.name = name;
    }

    public String name() {
        return name;
    }
}
