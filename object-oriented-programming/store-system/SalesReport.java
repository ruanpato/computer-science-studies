import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collection;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.SortedMap;
import java.util.TreeMap;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/**
 * What the store can say about its sales. Each report comes in two parts: a method that works it
 * out as a list or a map, and a method that lays it out as a table. The reports read the sales and
 * change nothing.
 */
final class SalesReport {
    private static final DateTimeFormatter MINUTE = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");

    /** The largest total first; sales of the same total stay in the order they were made. */
    private static final Comparator<Sale> LARGEST_FIRST =
            Comparator.comparing(Sale::total).reversed();

    /** The product with the most money in stock first, then by name. */
    private static final Comparator<Product> MOST_MONEY_IN_STOCK_FIRST =
            Comparator.comparing(SalesReport::moneyInStock).reversed().thenComparing(Product::name);

    private SalesReport() {}

    /** The totals of each product that was sold, the one that brought in the most money first. */
    static List<ProductTotal> byProduct(List<Sale> sales) {
        return byProduct(sales.stream());
    }

    /** The same for a stream of sales in the order they were made, in parallel or not. */
    static List<ProductTotal> byProduct(Stream<Sale> sales) {
        return sales
                .collect(Collectors.toMap(Sale::product, ProductTotal::new, ProductTotal::plus))
                .values()
                .stream()
                .sorted()
                .collect(Collectors.toList());
    }

    /** The same report as {@link #byProduct(List)}, written as a loop to be read next to it. */
    static List<ProductTotal> byProductInALoop(List<Sale> sales) {
        Map<String, ProductTotal> totals = new HashMap<>();
        for (Sale sale : sales) {
            ProductTotal ofSale = new ProductTotal(sale);
            ProductTotal before = totals.get(sale.product());
            totals.put(sale.product(), before == null ? ofSale : before.plus(ofSale));
        }
        List<ProductTotal> rows = new ArrayList<>(totals.values());
        Collections.sort(rows);
        return rows;
    }

    /** The totals of each kind of product, in alphabetical order. */
    static SortedMap<String, Totals> byKind(List<Sale> sales) {
        return sales.stream()
                .collect(Collectors.groupingBy(Sale::kind, TreeMap::new, Totals.ofSales()));
    }

    /** The totals of each day with a sale, from the oldest to the newest. */
    static SortedMap<LocalDate, Totals> byDay(List<Sale> sales) {
        return sales.stream()
                .collect(
                        Collectors.groupingBy(
                                sale -> sale.when().toLocalDate(), TreeMap::new, Totals.ofSales()));
    }

    /**
     * The {@code count} sales with the largest totals, or all of them when they are fewer.
     *
     * @throws InvalidQuantityException if the count is below 1
     */
    static List<Sale> largest(List<Sale> sales, int count) {
        return sales.stream()
                .sorted(LARGEST_FIRST)
                .limit(Require.atLeast("number of sales", 1, count))
                .collect(Collectors.toList());
    }

    /** The products in stock that no sale has, the one with the most money standing still first. */
    static List<Product> neverSold(List<Sale> sales, Collection<Product> products) {
        Set<String> sold = sales.stream().map(Sale::product).collect(Collectors.toSet());
        return products.stream()
                .filter(product -> product.stock() > 0)
                .filter(product -> !sold.contains(product.name()))
                .sorted(MOST_MONEY_IN_STOCK_FIRST)
                .collect(Collectors.toList());
    }

    /** The cells of a row, as texts. */
    private static String[] row(Object... cells) {
        return Arrays.stream(cells).map(Object::toString).toArray(String[]::new);
    }

    private static Money moneyInStock(Product product) {
        return product.unitPrice().times(product.stock());
    }

    /** The totals of each product, and a last row with the totals of the store. */
    static Table table(List<Sale> sales) {
        Totals everything = sales.stream().collect(Totals.ofSales());
        return new Table(3, "Kind", "Product", "Sales", "Units", "Total")
                .addAll(
                        byProduct(sales).stream()
                                .map(total ->
                                        row(
                                                total.kind(),
                                                total.product(),
                                                total.sales(),
                                                total.units(),
                                                total.total())))
                .add(
                        "Everything",
                        "",
                        String.valueOf(everything.sales()),
                        String.valueOf(everything.units()),
                        everything.total().toString());
    }

    /** One row per group of sales, under the name of what they were grouped by. */
    static Table table(String group, SortedMap<?, Totals> groups) {
        return new Table(3, group, "Sales", "Units", "Total")
                .addAll(
                        groups.entrySet().stream()
                                .map(entry ->
                                        row(
                                                entry.getKey(),
                                                entry.getValue().sales(),
                                                entry.getValue().units(),
                                                entry.getValue().total())));
    }

    /** One row per sale, in the order of the list. */
    static Table everySale(List<Sale> sales) {
        return new Table(2, "When", "Kind", "Product", "Rule", "Units", "Total")
                .addAll(
                        sales.stream()
                                .map(sale ->
                                        row(
                                                MINUTE.format(sale.when()),
                                                sale.kind(),
                                                sale.product(),
                                                sale.rule(),
                                                sale.quantity(),
                                                sale.total())));
    }

    /** One row per product, with what its stock would bring in at the unit price. */
    static Table stockTable(List<Product> products) {
        return new Table(3, "Kind", "Product", "Unit price", "In stock", "Worth")
                .addAll(
                        products.stream()
                                .map(product ->
                                        row(
                                                product.kind(),
                                                product.name(),
                                                product.unitPrice(),
                                                product.stock(),
                                                moneyInStock(product))));
    }
}
