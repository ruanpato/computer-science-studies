import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;

/** Keeps every change of the stock it was told about, sales and restocks alike. */
final class StockLog implements StockObserver {
    private final List<StockChange> changes = new ArrayList<>();

    @Override
    public void stockChanged(StockChange change) {
        changes.add(change);
    }

    /** The changes, in the order they happened; the list cannot be changed. */
    public List<StockChange> changes() {
        return Collections.unmodifiableList(changes);
    }

    /** One row per change. */
    public Table table() {
        Table table = new Table(3, "Product", "Before", "Change", "After");
        for (StockChange change : changes) {
            table.add(
                    change.product(),
                    String.valueOf(change.before()),
                    String.format(Locale.ROOT, "%+d", change.after() - change.before()),
                    String.valueOf(change.after()));
        }
        return table;
    }
}
