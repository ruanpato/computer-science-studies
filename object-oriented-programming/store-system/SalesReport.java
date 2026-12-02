import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** What the store can say about its sales. The sums are written as loops over the list of sales. */
final class SalesReport {
    private static final DateTimeFormatter MINUTE = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");

    private SalesReport() {}

    /** The totals of each product that was sold, the one that brought in the most money first. */
    static List<ProductTotal> byProduct(List<Sale> sales) {
        List<ProductTotal> totals = new ArrayList<>();
        for (Sale sale : sales) {
            ProductTotal ofProduct = null;
            for (ProductTotal total : totals) {
                if (total.product().equals(sale.product())) {
                    ofProduct = total;
                    break;
                }
            }
            if (ofProduct == null) {
                ofProduct = new ProductTotal(sale.kind(), sale.product());
                totals.add(ofProduct);
            }
            ofProduct.add(sale);
        }
        Collections.sort(totals);
        return totals;
    }

    /** The totals of each product, and a last row with the totals of the store. */
    static Table table(List<Sale> sales) {
        Table table = new Table(3, "Kind", "Product", "Sales", "Units", "Total");
        long units = 0;
        Money total = Money.ZERO;
        for (ProductTotal row : byProduct(sales)) {
            table.add(
                    row.kind(),
                    row.product(),
                    String.valueOf(row.sales()),
                    String.valueOf(row.units()),
                    row.total().toString());
            units += row.units();
            total = total.plus(row.total());
        }
        return table.add(
                "Everything",
                "",
                String.valueOf(sales.size()),
                String.valueOf(units),
                total.toString());
    }

    /** One row per sale, in the order they were made. */
    static Table everySale(List<Sale> sales) {
        Table table = new Table(1, "When", "Kind", "Product", "Units", "Rule", "Total");
        for (Sale sale : sales) {
            table.add(
                    MINUTE.format(sale.when()),
                    sale.kind(),
                    sale.product(),
                    String.valueOf(sale.quantity()),
                    sale.rule(),
                    sale.total().toString());
        }
        return table;
    }
}
