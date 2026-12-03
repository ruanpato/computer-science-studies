import java.util.stream.Collector;
import java.util.stream.Collectors;

/**
 * What a group of sales adds up to: how many they are, how many units they sold and for how much.
 * It never changes; adding two groups gives a third one, and the order of the additions does not
 * change the result.
 */
final class Totals {
    /** The totals of no sale. */
    static final Totals NONE = new Totals(0, 0, Money.ZERO);

    private final long sales;
    private final long units;
    private final Money total;

    private Totals(long sales, long units, Money total) {
        this.sales = sales;
        this.units = units;
        this.total = total;
    }

    /** The totals of one sale. */
    static Totals of(Sale sale) {
        return new Totals(1, sale.quantity(), sale.total());
    }

    Totals plus(Totals other) {
        return new Totals(sales + other.sales, units + other.units, total.plus(other.total));
    }

    /** Adds up the sales of a stream, or of each group that a stream is sorted into. */
    static Collector<Sale, ?, Totals> ofSales() {
        return Collectors.reducing(NONE, Totals::of, Totals::plus);
    }

    public long sales() {
        return sales;
    }

    public long units() {
        return units;
    }

    public Money total() {
        return total;
    }
}
