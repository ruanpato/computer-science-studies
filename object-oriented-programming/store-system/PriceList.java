import java.io.IOException;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/** The price table of the products, and its copy in a text file in UTF-8. */
final class PriceList {
    private PriceList() {}

    /**
     * The table of what {@code quantity} units of each item cost, by the rule of its kind.
     *
     * @throws InvalidQuantityException if the quantity is negative
     */
    static Table table(List<? extends Product> items, int quantity) {
        Table table = new Table(true, "Kind", "Name", "Rule", "Total");
        for (Product item : items) {
            table.add(
                    item.kind(),
                    item.name(),
                    item.pricingRule(),
                    item.priceFor(quantity).toString());
        }
        return table;
    }

    /**
     * Writes what {@code quantity} units of each product cost to {@code file}, replacing what it
     * held. The writer is closed when the method returns, whether the writing worked or not.
     *
     * @throws InvalidQuantityException if the quantity is negative; then no file is opened
     * @throws IOException if the file cannot be opened or written
     */
    static void save(Path file, List<? extends Product> products, int quantity) throws IOException {
        Table table = table(products, quantity);
        try (Writer out = Files.newBufferedWriter(file, StandardCharsets.UTF_8)) {
            out.write("|   Price of " + quantity + " of each product|\n");
            out.write(table.toString());
        }
    }
}
