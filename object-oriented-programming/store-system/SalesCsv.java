import java.io.IOException;
import java.nio.file.Path;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * The sales as comma-separated values, for a spreadsheet: a header and one line per sale. A value
 * with a comma, a quotation mark or the end of a line inside goes between quotation marks, and each
 * quotation mark inside it is written twice.
 */
final class SalesCsv {
    private SalesCsv() {}

    /**
     * Writes the sales to {@code file}, replacing what it held.
     *
     * @throws IOException if the file cannot be written; then it is as it was
     */
    static void save(Path file, List<Sale> sales) throws IOException {
        List<String> lines = new ArrayList<>();
        lines.add("when,kind,product,rule,units,total");
        for (Sale sale : sales) {
            lines.add(
                    line(
                            DateTimeFormatter.ISO_LOCAL_DATE_TIME.format(sale.when()),
                            sale.kind(),
                            sale.product(),
                            sale.rule(),
                            String.valueOf(sale.quantity()),
                            sale.total().decimal()));
        }
        TextFile.replace(file, lines);
    }

    private static String line(String... values) {
        List<String> quoted = new ArrayList<>();
        for (String value : Arrays.asList(values)) {
            quoted.add(quote(value));
        }
        return String.join(",", quoted);
    }

    private static String quote(String value) {
        boolean plain =
                value.indexOf(',') < 0
                        && value.indexOf('"') < 0
                        && value.indexOf('\n') < 0
                        && value.indexOf('\r') < 0;
        return plain ? value : '"' + value.replace("\"", "\"\"") + '"';
    }
}
