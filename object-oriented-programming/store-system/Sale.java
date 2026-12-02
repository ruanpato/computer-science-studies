import java.time.LocalDateTime;
import java.util.Objects;

/**
 * A sale that was made: when, what, how many units, by which rule and for how much. It never
 * changes, and it keeps its own copy of what the product said at the time, so a later change of the
 * product leaves the past sales as they were.
 */
final class Sale {
    private final LocalDateTime when;
    private final String kind;
    private final String product;
    private final int quantity;
    private final String rule;
    private final Money total;

    /**
     * @throws InvalidNameException if the kind, the name of the product or the rule is blank
     * @throws InvalidQuantityException if the quantity is below 1
     * @throws InvalidPriceException if the total is negative
     */
    public Sale(
            LocalDateTime when,
            String kind,
            String product,
            int quantity,
            String rule,
            Money total) {
        this.when = Objects.requireNonNull(when, "when");
        this.kind = Require.name("kind of the product sold", kind);
        this.product = Require.name("name of the product sold", product);
        this.quantity = Require.atLeast("quantity sold", 1, quantity);
        this.rule = Require.name("pricing rule of a sale", rule);
        this.total = Require.notNegative("total of a sale", total);
    }

    public LocalDateTime when() {
        return when;
    }

    public String kind() {
        return kind;
    }

    public String product() {
        return product;
    }

    public int quantity() {
        return quantity;
    }

    public String rule() {
        return rule;
    }

    public Money total() {
        return total;
    }
}
