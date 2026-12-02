import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.List;

/** The data card and the price table of each kind of product, reached through Product. */
class ProductTest {
    private final Product drink = new Drink("Corote", "100", 500, 150, Money.of("1.5"));
    private final Product returnable =
            new ReturnableDrink(
                    "Litrão Estupidamente Gelado",
                    "4.7",
                    1000,
                    48,
                    Money.of("8.9"),
                    Money.of("1.5"));
    private final Product snack = new Snack("Pastel de Vento", "air", 30, Money.of("2.0"));

    @Test
    void eachKindNamesItself() {
        assertEquals("Drink", drink.kind());
        assertEquals("Returnable drink", returnable.kind());
        assertEquals("Snack", snack.kind());
    }

    @Test
    void eachCardHasTheSharedLinesAndTheLinesOfItsKind() {
        assertEquals(
                "\n|   Kind: Drink|\n|   Name: Corote|\n|   Alcohol content: 100%|\n"
                        + "|   Quantity: 500.0ml|\n|   Price: 1.5|\n|   Quantity in stock: 150|\n",
                drink.toString());
        assertTrue(returnable.toString().contains("|   Quantity: 1000.0ml|\n"));
        assertTrue(returnable.toString().contains("|   Bottle deposit: 1.5|\n|   Price: 8.9|"));
        assertEquals(
                "\n|   Kind: Snack|\n|   Name: Pastel de Vento|\n|   Filling: air|\n"
                        + "|   Price: 2.0|\n|   Quantity in stock: 30|\n",
                snack.toString());
    }

    @Test
    void restockingAddsToTheStock() {
        snack.restock(5);

        assertEquals(35, snack.stock());
        assertTrue(snack.checkStock(35));
    }

    @Test
    void thePriceTableHasOneAlignedRowPerProduct() {
        List<Product> products = Arrays.asList(drink, returnable, snack);

        String[] lines = ProductsMenu.priceTable(products, 3).toString().split("\n");

        assertEquals(4, lines.length);
        for (String line : lines) {
            assertEquals(lines[0].length(), line.length(), line);
        }
        assertTrue(lines[3].startsWith("|   Snack             Pastel de Vento"));
        assertTrue(lines[3].endsWith("3 for the price of 2" + "           4|"), lines[3]);
    }
}
