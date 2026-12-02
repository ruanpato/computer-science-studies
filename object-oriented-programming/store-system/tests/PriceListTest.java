import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;

/** The price table saved to a file, and the two ways saving it can fail. */
class PriceListTest {
    @TempDir Path folder;

    private final List<Product> products =
            Arrays.asList(
                    new Drink("Corote", "100", 500, 150, Money.of("1.5")),
                    new Snack("Pastel de Vento", "air", 30, Money.of("2.0")));

    @Test
    void theFileHoldsTheTableThatTheMenuPrints() throws IOException {
        Path file = folder.resolve("prices.txt");

        PriceList.save(file, products, 3);

        String expected =
                "|   Price of 3 of each product|\n"
                        + ProductsMenu.priceTable(products, 3).toString();
        assertEquals(expected, new String(Files.readAllBytes(file), StandardCharsets.UTF_8));
    }

    @Test
    void savingAgainReplacesTheFile() throws IOException {
        Path file = folder.resolve("prices.txt");

        PriceList.save(file, products, 30);
        PriceList.save(file, products, 1);

        List<String> lines = Files.readAllLines(file, StandardCharsets.UTF_8);
        assertEquals("|   Price of 1 of each product|", lines.get(0));
        assertEquals(4, lines.size());
    }

    @Test
    void aFolderThatDoesNotExistIsReportedAndCreatesNothing() {
        Path file = folder.resolve("no-such-folder").resolve("prices.txt");

        assertThrows(NoSuchFileException.class, () -> PriceList.save(file, products, 3));

        assertFalse(Files.exists(file.getParent()));
    }

    @Test
    void aNegativeQuantityOpensNoFile() {
        Path file = folder.resolve("prices.txt");

        assertThrows(InvalidQuantityException.class, () -> PriceList.save(file, products, -1));

        assertFalse(Files.exists(file));
    }
}
