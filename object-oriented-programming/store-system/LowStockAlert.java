import java.util.Objects;
import java.util.function.Consumer;

/**
 * Says when a product falls to the last units, and when it sells out. It speaks once, at the change
 * that crosses the limit, and not at every sale below it.
 */
final class LowStockAlert implements StockObserver {
    private final int limit;
    private final Consumer<String> say;

    /**
     * @param limit the number of units that is already low
     * @param say what to do with the message, such as printing it
     * @throws InvalidQuantityException if the limit is below 1
     */
    LowStockAlert(int limit, Consumer<String> say) {
        this.limit = Require.atLeast("limit of a low stock", 1, limit);
        this.say = Objects.requireNonNull(say, "say");
    }

    @Override
    public void stockChanged(StockChange change) {
        if (change.after() == 0) {
            say.accept("Sold out: " + change.product() + ".");
        } else if (change.before() > limit && change.after() <= limit) {
            say.accept("Low stock: " + change.after() + " of " + change.product() + ".");
        }
    }
}
