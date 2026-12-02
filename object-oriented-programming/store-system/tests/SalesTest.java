import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.time.Clock;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Sales recorded by the store, and the report of the totals per product. */
class SalesTest {
    private static final LocalDateTime FRIDAY = LocalDateTime.of(2026, 5, 1, 18, 30, 15);

    private final Store store =
            new Store(
                    new Company("Bodega do Joãozin", "none", "none"),
                    Clock.fixed(Instant.parse("2026-05-01T18:30:15.987Z"), ZoneOffset.UTC));

    @BeforeEach
    void stockTheStore() throws DuplicateProductException {
        store.catalog().add(new Drink("Corote", "100", 500, 150, Money.of("1.5")));
        store.catalog().add(new Snack("Pastel de Vento", "air", 30, Money.of("2")));
    }

    @Test
    void aSaleKeepsWhatWasSoldAndWhen() throws StoreException {
        Sale sale = store.sell("Pastel de Vento", 3);

        assertEquals(FRIDAY, sale.when());
        assertEquals("Snack", sale.kind());
        assertEquals("Pastel de Vento", sale.product());
        assertEquals(3, sale.quantity());
        assertEquals("3 for the price of 2", sale.rule());
        assertEquals(Money.of("4"), sale.total());
        assertEquals(Collections.singletonList(sale), store.sales());
        assertEquals(27, store.catalog().find("Pastel de Vento").stock());
    }

    @Test
    void aRefusedSaleIsNotRecordedAndTakesNoStock() throws StoreException {
        assertThrows(UnknownProductException.class, () -> store.sell("Água", 1));
        assertThrows(InsufficientStockException.class, () -> store.sell("Corote", 151));
        assertThrows(InvalidQuantityException.class, () -> store.sell("Corote", 0));

        assertTrue(store.sales().isEmpty());
        assertEquals(150, store.catalog().find("Corote").stock());
    }

    @Test
    void theListOfSalesCannotBeChangedFromOutside() throws StoreException {
        store.sell("Corote", 1);

        assertThrows(UnsupportedOperationException.class, () -> store.sales().clear());
    }

    @Test
    void aSaleOfNothingOrWithANegativeTotalCannotBeBuilt() {
        assertThrows(
                InvalidQuantityException.class,
                () -> new Sale(FRIDAY, "Drink", "Corote", 0, "unit price", Money.ZERO));
        assertThrows(
                InvalidPriceException.class,
                () -> new Sale(FRIDAY, "Drink", "Corote", 1, "unit price", Money.of("-1")));
        assertThrows(
                InvalidNameException.class,
                () -> new Sale(FRIDAY, "Drink", " ", 1, "unit price", Money.of("1")));
    }

    @Test
    void theReportAddsTheSalesOfEachProductAndPutsTheLargestTotalFirst() throws StoreException {
        store.sell("Pastel de Vento", 3);
        store.sell("Corote", 10);
        store.sell("Pastel de Vento", 7);

        assertEquals(
                "|   Kind        Product          Sales  Units  Total|\n"
                        + "|   Drink       Corote               1     10     15|\n"
                        + "|   Snack       Pastel de Vento      2     10     14|\n"
                        + "|   Everything                       3     20     29|\n",
                SalesReport.table(store.sales()).toString());
    }

    @Test
    void productsWithTheSameTotalFollowTheirNames() throws StoreException {
        store.sell("Pastel de Vento", 4);
        store.sell("Corote", 4);

        List<ProductTotal> totals = SalesReport.byProduct(store.sales());

        assertEquals(Money.of("6"), totals.get(0).total());
        assertEquals(Money.of("6"), totals.get(1).total());
        assertEquals("Corote", totals.get(0).product());
        assertEquals("Pastel de Vento", totals.get(1).product());
    }

    @Test
    void everySaleHasARowWithItsDateAndRule() throws StoreException {
        store.sell("Corote", 10);

        assertEquals(
                "|   When              Kind   Product  Units  Rule        Total|\n"
                        + "|   2026-05-01 18:30  Drink  Corote   10     unit price     15|\n",
                SalesReport.everySale(store.sales()).toString());
    }

    @Test
    void theSalesExplainTheStockAndTheOrderOfTheSalesDoesNotChangeTheTotals()
            throws StoreException {
        Random random = new Random(1938);
        Product corote = store.catalog().find("Corote");
        int restocked = 0;
        for (int i = 0; i < 300; i++) {
            int amount = 1 + random.nextInt(40);
            if (random.nextBoolean()) {
                corote.restock(amount);
                restocked += amount;
            } else if (corote.checkStock(amount)) {
                store.sell("Corote", amount);
            } else {
                assertThrows(InsufficientStockException.class, () -> store.sell("Corote", amount));
            }
        }
        store.sell("Pastel de Vento", 5);

        List<Sale> shuffled = new ArrayList<>(store.sales());
        Collections.shuffle(shuffled, random);
        String report = SalesReport.table(store.sales()).toString();
        long sold = 0;
        for (ProductTotal total : SalesReport.byProduct(store.sales())) {
            if (total.product().equals("Corote")) {
                sold = total.units();
            }
        }

        assertEquals(150 + restocked - sold, corote.stock());
        assertEquals(report, SalesReport.table(shuffled).toString());
    }
}
