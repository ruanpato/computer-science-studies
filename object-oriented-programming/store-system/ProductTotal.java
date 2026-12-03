import java.util.Comparator;

/**
 * What one product sold: in how many sales, how many units and for how much. The product that
 * brought in the most money comes first; products that brought in the same follow their names.
 */
final class ProductTotal implements Comparable<ProductTotal> {
    private static final Comparator<ProductTotal> MOST_MONEY_FIRST =
            Comparator.comparing(ProductTotal::total)
                    .reversed()
                    .thenComparing(ProductTotal::product);

    private final String kind;
    private final String product;
    private final Totals totals;

    private ProductTotal(String kind, String product, Totals totals) {
        this.kind = kind;
        this.product = product;
        this.totals = totals;
    }

    /** What the product of one sale sold in it. */
    ProductTotal(Sale sale) {
        this(sale.kind(), sale.product(), Totals.of(sale));
    }

    /** This and what the same product sold in later sales; the kind is the one of the first. */
    ProductTotal plus(ProductTotal later) {
        return new ProductTotal(kind, product, totals.plus(later.totals));
    }

    public String kind() {
        return kind;
    }

    public String product() {
        return product;
    }

    public long sales() {
        return totals.sales();
    }

    public long units() {
        return totals.units();
    }

    public Money total() {
        return totals.total();
    }

    @Override
    public int compareTo(ProductTotal other) {
        return MOST_MONEY_FIRST.compare(this, other);
    }
}
