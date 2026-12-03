import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/**
 * Who watches a stock. A change is told to each observer, in the order they came in, and nothing
 * that an observer does can undo it: one that fails does not keep the others from being told, one
 * that leaves or brings another in does so from the next change on, and none can change the stock
 * while a change is being told.
 */
final class StockObservers {
    private final List<StockObserver> observers = new ArrayList<>();
    private boolean telling;

    /** Adds an observer, unless it is already here. */
    void add(StockObserver observer) {
        if (!observers.contains(Objects.requireNonNull(observer, "observer"))) {
            observers.add(observer);
        }
    }

    /** Takes an observer out; one that is not here changes nothing. */
    void remove(StockObserver observer) {
        observers.remove(observer);
    }

    /**
     * Refuses a change of the stock that an observer asks for.
     *
     * @throws IllegalStateException if a change is being told
     */
    void checkNotTelling() {
        if (telling) {
            throw new IllegalStateException("an observer of the stock cannot change it");
        }
    }

    /**
     * Tells a change to every observer. What an observer throws goes to the handler of uncaught
     * exceptions of the thread, which prints it unless the program sets another one.
     */
    void tell(StockChange change) {
        telling = true;
        try {
            for (StockObserver observer : new ArrayList<>(observers)) {
                try {
                    observer.stockChanged(change);
                } catch (RuntimeException e) {
                    Thread thread = Thread.currentThread();
                    thread.getUncaughtExceptionHandler().uncaughtException(thread, e);
                }
            }
        } finally {
            telling = false;
        }
    }
}
