/**
 * What one product sold: in how many sales, how many units and for how much. The product that
 * brought in the most money comes first; products that brought in the same follow their names.
 */
final class ProductTotal implements Comparable<ProductTotal> {
    private final String kind;
    private final String product;
    private int sales;
    private long units;
    private Money total = Money.ZERO;

    ProductTotal(String kind, String product) {
        this.kind = kind;
        this.product = product;
    }

    void add(Sale sale) {
        sales++;
        units += sale.quantity();
        total = total.plus(sale.total());
    }

    public String kind() {
        return kind;
    }

    public String product() {
        return product;
    }

    public int sales() {
        return sales;
    }

    public long units() {
        return units;
    }

    public Money total() {
        return total;
    }

    @Override
    public int compareTo(ProductTotal other) {
        int byTotal = other.total.compareTo(total);
        return byTotal != 0 ? byTotal : product.compareTo(other.product);
    }
}
