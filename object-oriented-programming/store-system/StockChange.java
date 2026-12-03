/** What happened to the stock of one product: how many units it had and how many it has now. */
final class StockChange {
    private final String product;
    private final int before;
    private final int after;

    StockChange(String product, int before, int after) {
        this.product = product;
        this.before = before;
        this.after = after;
    }

    /** The name of the product. */
    public String product() {
        return product;
    }

    public int before() {
        return before;
    }

    public int after() {
        return after;
    }
}
