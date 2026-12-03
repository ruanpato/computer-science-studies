import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

/** Who watches the stock: what each observer hears, and what it cannot do to a sale. */
class StockObserverTest {
    private final Store store = new Store(new Company("Bodega do Joãozin", "none", "none"));
    private final Catalog catalog = store.catalog();
    private final Product corote = new Drink("Corote", "100", 500, 10, Money.of("1.5"));
    private final Product pastel = new Snack("Pastel de Vento", "air", 30, Money.of("2"));
    private final List<String> heard = new ArrayList<>();
    private final List<Throwable> failures = new ArrayList<>();

    private Thread.UncaughtExceptionHandler handlerBefore;

    @BeforeEach
    void stockTheStoreAndCollectTheFailures() throws DuplicateProductException {
        catalog.add(corote);
        catalog.add(pastel);
        handlerBefore = Thread.currentThread().getUncaughtExceptionHandler();
        Thread.currentThread().setUncaughtExceptionHandler((thread, e) -> failures.add(e));
    }

    @AfterEach
    void putTheHandlerBack() {
        Thread.currentThread().setUncaughtExceptionHandler(handlerBefore);
    }

    private StockObserver listener(String name) {
        return change ->
                heard.add(
                        name
                                + ": "
                                + change.product()
                                + " "
                                + change.before()
                                + " to "
                                + change.after());
    }

    @Test
    void anObserverHearsOfSalesAndRestocksOfEveryProductOnceEach() throws StoreException {
        catalog.addStockObserver(listener("Ana"));

        store.sell("Corote", 4);
        pastel.restock(5);
        corote.sell(1);

        assertEquals(
                Arrays.asList(
                        "Ana: Corote 10 to 6",
                        "Ana: Pastel de Vento 30 to 35",
                        "Ana: Corote 6 to 5"),
                heard);
    }

    @Test
    void aProductAddedAfterTheObserverIsWatchedToo() throws StoreException {
        catalog.addStockObserver(listener("Ana"));
        catalog.add(new Snack("Ovo Colorido", "a mystery", 2, Money.of("1.25")));

        store.sell("Ovo Colorido", 2);

        assertEquals(Collections.singletonList("Ana: Ovo Colorido 2 to 0"), heard);
    }

    @Test
    void aRefusedSaleOrRestockTellsNobody() {
        catalog.addStockObserver(listener("Ana"));

        assertThrows(InsufficientStockException.class, () -> store.sell("Corote", 11));
        assertThrows(InvalidQuantityException.class, () -> store.sell("Corote", 0));
        assertThrows(InvalidQuantityException.class, () -> corote.restock(-1));
        assertThrows(InvalidQuantityException.class, () -> corote.restock(Integer.MAX_VALUE));

        assertTrue(heard.isEmpty(), heard.toString());
    }

    @Test
    void observersHearInTheOrderTheyCameAndEachOnce() throws StoreException {
        StockObserver ana = listener("Ana");
        catalog.addStockObserver(ana);
        catalog.addStockObserver(listener("Bia"));
        catalog.addStockObserver(ana);

        store.sell("Corote", 1);

        assertEquals(Arrays.asList("Ana: Corote 10 to 9", "Bia: Corote 10 to 9"), heard);
    }

    @Test
    void anObserverThatFailsStopsNeitherTheSaleNorTheOtherObservers() throws StoreException {
        RuntimeException failure = new RuntimeException("the printer ate the paper");
        catalog.addStockObserver(listener("Ana"));
        catalog.addStockObserver(change -> {
            throw failure;
        });
        catalog.addStockObserver(listener("Bia"));

        Sale sale = store.sell("Corote", 4);
        corote.restock(1);

        assertEquals(Money.of("6"), sale.total());
        assertEquals(Collections.singletonList(sale), store.sales());
        assertEquals(7, corote.stock());
        assertEquals(
                Arrays.asList(
                        "Ana: Corote 10 to 6",
                        "Bia: Corote 10 to 6",
                        "Ana: Corote 6 to 7",
                        "Bia: Corote 6 to 7"),
                heard);
        assertEquals(Arrays.asList(failure, failure), failures);
    }

    @Test
    void anObserverThatLeavesWhileAChangeIsToldSilencesNobodyElse() throws StoreException {
        StockObserver[] bia = new StockObserver[1];
        bia[0] =
                change -> {
                    listener("Bia").stockChanged(change);
                    catalog.removeStockObserver(bia[0]);
                };
        catalog.addStockObserver(listener("Ana"));
        catalog.addStockObserver(bia[0]);
        // With Bia second to last, a plain loop over the list would end before Caio, with no error.
        catalog.addStockObserver(listener("Caio"));

        store.sell("Corote", 1);
        store.sell("Corote", 1);

        assertEquals(
                Arrays.asList(
                        "Ana: Corote 10 to 9",
                        "Bia: Corote 10 to 9",
                        "Caio: Corote 10 to 9",
                        "Ana: Corote 9 to 8",
                        "Caio: Corote 9 to 8"),
                heard);
        assertTrue(failures.isEmpty(), failures.toString());
    }

    @Test
    void whoLeavesOrComesInDuringAChangeDoesSoFromTheNextOneOn() throws StoreException {
        StockObserver caio = listener("Caio");
        StockObserver bia = listener("Bia");
        catalog.addStockObserver(change -> {
            catalog.removeStockObserver(bia);
            catalog.addStockObserver(caio);
        });
        catalog.addStockObserver(bia);

        store.sell("Corote", 1);
        store.sell("Corote", 1);

        assertEquals(Arrays.asList("Bia: Corote 10 to 9", "Caio: Corote 9 to 8"), heard);
    }

    @Test
    void anObserverCannotSellOrRestockWhileAChangeIsTold() throws StoreException {
        catalog.addStockObserver(change -> corote.restock(100));
        catalog.addStockObserver(change -> pastel.restock(100));
        catalog.addStockObserver(change -> {
            try {
                store.sell("Pastel de Vento", 1);
            } catch (StoreException e) {
                throw new AssertionError(e);
            }
        });
        catalog.addStockObserver(listener("Ana"));

        Sale sale = store.sell("Corote", 4);

        assertEquals(6, corote.stock());
        assertEquals(30, pastel.stock());
        assertEquals(Collections.singletonList(sale), store.sales());
        assertEquals(Collections.singletonList("Ana: Corote 10 to 6"), heard);
        assertEquals(3, failures.size());
        for (Throwable failure : failures) {
            assertSame(IllegalStateException.class, failure.getClass());
        }
    }

    @Test
    void theStockCanChangeAgainAfterAnObserverFailed() throws StoreException {
        catalog.addStockObserver(change -> corote.restock(1));

        store.sell("Corote", 1);
        corote.restock(5);

        assertEquals(14, corote.stock());
    }

    @Test
    void theAlertSpeaksWhenTheStockCrossesTheLimitAndWhenItEnds() throws StoreException {
        catalog.addStockObserver(new LowStockAlert(5, heard::add));

        store.sell("Corote", 4); // 6 left
        assertTrue(heard.isEmpty());
        store.sell("Corote", 1); // 5 left
        store.sell("Corote", 1); // 4 left: already said
        corote.restock(1); // 5 left, and going up
        assertEquals(Collections.singletonList("Low stock: 5 of Corote."), heard);

        store.sell("Corote", 5);
        corote.restock(20);
        store.sell("Corote", 18);
        corote.restock(8);
        store.sell("Corote", 10);

        assertEquals(
                Arrays.asList(
                        "Low stock: 5 of Corote.",
                        "Sold out: Corote.",
                        "Low stock: 2 of Corote.",
                        "Sold out: Corote."),
                heard);
        assertThrows(InvalidQuantityException.class, () -> new LowStockAlert(0, heard::add));
    }

    @Test
    void theLogExplainsTheStockWithTheRestocksThatTheSalesDoNotShow() throws StoreException {
        StockLog log = new StockLog();
        catalog.addStockObserver(log);

        store.sell("Corote", 10);
        corote.restock(25);
        store.sell("Pastel de Vento", 3);

        assertEquals(
                "|   Product          Before  Change  After|\n"
                        + "|   Corote               10     -10      0|\n"
                        + "|   Corote                0     +25     25|\n"
                        + "|   Pastel de Vento      30      -3     27|\n",
                log.table().toString());
        assertThrows(UnsupportedOperationException.class, () -> log.changes().clear());
    }

    @Test
    void aLoadedStoreHasNoObserversUntilSomeoneAddsThem(@TempDir Path folder) throws Exception {
        catalog.addStockObserver(listener("Ana"));
        Path file = folder.resolve("store.txt");

        StoreFile.save(file, store);
        StoreFile.load(file).sell("Corote", 1);

        assertTrue(heard.isEmpty(), heard.toString());
        assertEquals(10, corote.stock());
    }

    @Test
    void aProductInNoCatalogIsSoldWithoutAnyone() throws StoreException {
        Product alone = new Snack("Chiclete Mascado", "regret", 1, Money.of("0.45"));

        assertEquals(Money.of("0.45"), alone.sell(1));
        assertEquals(0, alone.stock());
    }
}
