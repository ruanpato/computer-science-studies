import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDateTime;
import java.util.Arrays;
import java.util.Collections;

/** The sales written for a spreadsheet. */
class SalesCsvTest {
    @TempDir Path folder;

    private static Sale sale(String product, String total) {
        LocalDateTime when = LocalDateTime.of(2026, 6, 24, 0, 15);
        return new Sale(when, "Snack", product, 2, "unit price", Money.of(total));
    }

    private String save(Sale... sales) throws IOException {
        Path file = folder.resolve("sales.csv");
        SalesCsv.save(file, Arrays.asList(sales));
        return new String(Files.readAllBytes(file), StandardCharsets.UTF_8);
    }

    @Test
    void aStoreWithoutSalesHasOnlyTheHeader() throws IOException {
        Path file = folder.resolve("sales.csv");

        SalesCsv.save(file, Collections.emptyList());

        assertEquals(
                Collections.singletonList("when,kind,product,rule,units,total"),
                Files.readAllLines(file, StandardCharsets.UTF_8));
    }

    @Test
    void eachSaleIsALineWithItsDateInFullAndADecimalPoint() throws IOException {
        assertEquals(
                "when,kind,product,rule,units,total\n"
                        + "2026-06-24T00:15:00,Snack,Pé de Moleque,unit price,2,13.0\n"
                        + "2026-06-24T00:15:00,Snack,Coxinha,unit price,2,7.5\n",
                save(sale("Pé de Moleque", "13"), sale("Coxinha", "7.5")));
    }

    @Test
    void aValueWithACommaAQuotationMarkOrALineEndIsQuoted() throws IOException {
        String[] lines =
                save(
                                sale("Pastel, the big one", "1"),
                                sale("The \"fresh\" one", "1"),
                                sale("Two\nlines", "1"))
                        .split("\n", 2);

        assertEquals(
                "2026-06-24T00:15:00,Snack,\"Pastel, the big one\",unit price,2,1.0\n"
                        + "2026-06-24T00:15:00,Snack,\"The \"\"fresh\"\" one\",unit price,2,1.0\n"
                        + "2026-06-24T00:15:00,Snack,\"Two\nlines\",unit price,2,1.0\n",
                lines[1]);
    }
}
