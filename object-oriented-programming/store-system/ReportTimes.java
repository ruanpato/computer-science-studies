import java.io.PrintStream;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.function.Function;

/**
 * Times the totals per product written as a loop, as a stream and as a parallel stream, on invented
 * sales, and prints the median of several runs of each. The times depend on the machine and on what
 * else it is doing; the totals do not, and each run is checked against the loop.
 */
final class ReportTimes {
    private static final int[] SIZES = {100, 10_000, 1_000_000};
    private static final int ROUNDS = 31;
    private static final int PRODUCTS = 500;
    private static final long SEED = 130;

    private ReportTimes() {}

    public static void main(String[] args) {
        System.out.println(
                "Totals per product, "
                        + PRODUCTS
                        + " products, median of "
                        + ROUNDS
                        + " runs, "
                        + Runtime.getRuntime().availableProcessors()
                        + " processors");
        print(System.out, SIZES, ROUNDS);
    }

    /** Prints one row per number of sales; the first one is measured twice, to warm up. */
    static void print(PrintStream out, int[] sizes, int rounds) {
        microseconds(sales(sizes[0]), rounds);
        out.println(String.format("%9s  %12s  %12s  %12s", "sales", "loop", "stream", "parallel"));
        for (int size : sizes) {
            double[] times = microseconds(sales(size), rounds);
            out.println(
                    String.format(
                            Locale.ROOT,
                            "%9d  %9.1f us  %9.1f us  %9.1f us",
                            size,
                            times[0],
                            times[1],
                            times[2]));
        }
    }

    /** The median time of the loop, the stream and the parallel stream, in microseconds. */
    private static double[] microseconds(List<Sale> sales, int rounds) {
        List<Function<List<Sale>, List<ProductTotal>>> forms =
                Arrays.asList(
                        SalesReport::byProductInALoop,
                        SalesReport::byProduct,
                        list -> SalesReport.byProduct(list.parallelStream()));
        String expected = describe(SalesReport.byProductInALoop(sales));
        long[][] times = new long[forms.size()][rounds];
        // The three forms take turns, so that a busy moment of the machine falls on all of them.
        for (int round = 0; round < rounds; round++) {
            for (int form = 0; form < forms.size(); form++) {
                long start = System.nanoTime();
                List<ProductTotal> totals = forms.get(form).apply(sales);
                times[form][round] = System.nanoTime() - start;
                if (!describe(totals).equals(expected)) {
                    throw new IllegalStateException("form " + form + " gave other totals");
                }
            }
        }
        return Arrays.stream(times)
                .mapToDouble(ofForm -> Arrays.stream(ofForm).sorted().toArray()[rounds / 2] / 1e3)
                .toArray();
    }

    /** The totals as one text, to be compared. */
    static String describe(List<ProductTotal> totals) {
        StringBuilder text = new StringBuilder();
        for (ProductTotal row : totals) {
            text.append(row.kind()).append('|').append(row.product()).append('|');
            text.append(row.sales()).append('|').append(row.units()).append('|');
            text.append(row.total()).append('\n');
        }
        return text.toString();
    }

    /** Invented sales, always the same ones for the same number. */
    static List<Sale> sales(int count) {
        Random random = new Random(SEED);
        LocalDateTime opening = LocalDateTime.of(2026, 1, 1, 8, 0);
        List<Sale> sales = new ArrayList<>(count);
        for (int i = 0; i < count; i++) {
            int product = random.nextInt(PRODUCTS);
            int quantity = 1 + random.nextInt(12);
            sales.add(
                    new Sale(
                            opening.plusMinutes(i),
                            product % 2 == 0 ? "Drink" : "Snack",
                            "Mystery number " + product,
                            quantity,
                            "unit price",
                            Money.of("0.05").times(1 + product).times(quantity)));
        }
        return sales;
    }
}
