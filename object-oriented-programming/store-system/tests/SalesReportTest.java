import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Random;
import java.util.stream.Collectors;
import java.util.stream.IntStream;

/**
 * Every report on nine invented sales, with the results worked out by hand, and the three forms of
 * the totals per product on sales drawn by a generator.
 */
class SalesReportTest {
    private static final List<Sale> SALES =
            Collections.unmodifiableList(
                    Arrays.asList(
                            sale(12, 18, 0, "Drink", "Corote", 10, "15"),
                            sale(12, 19, 0, "Snack", "Pastel de Vento", 3, "4"),
                            sale(12, 23, 59, "Returnable drink", "Litrão Gelado", 2, "18.8"),
                            sale(13, 0, 0, "Drink", "Corote", 10, "12"),
                            sale(13, 10, 0, "Snack", "Coxinha de Ontem", 4, "10.5"),
                            sale(13, 12, 0, "Snack", "Pastel de Vento", 7, "10"),
                            sale(15, 9, 0, "Drink", "Whisky", 1, "300.5"),
                            sale(15, 9, 30, "Snack", "Ovo Colorido", 12, "10"),
                            sale(15, 10, 0, "Drink", "Corote", 1, "1.5")));

    private static Sale sale(
            int day, int hour, int minute, String kind, String product, int units, String total) {
        LocalDateTime when = LocalDateTime.of(2026, 6, day, hour, minute);
        return new Sale(when, kind, product, units, "some rule", Money.of(total));
    }

    @Test
    void theTotalsPerProductStartWithTheOneThatBroughtInTheMostMoney() {
        assertEquals(
                "|   Kind              Product           Sales  Units  Total|\n"
                        + "|   Drink             Whisky                1      1  300.5|\n"
                        + "|   Drink             Corote                3     21   28.5|\n"
                        + "|   Returnable drink  Litrão Gelado         1      2   18.8|\n"
                        + "|   Snack             Pastel de Vento       2     10     14|\n"
                        + "|   Snack             Coxinha de Ontem      1      4   10.5|\n"
                        + "|   Snack             Ovo Colorido          1     12     10|\n"
                        + "|   Everything                              9     50  382.3|\n",
                SalesReport.table(SALES).toString());
    }

    @Test
    void theTotalsPerKindFollowTheAlphabet() {
        assertEquals(
                "|   Kind              Sales  Units  Total|\n"
                        + "|   Drink                 4     22    329|\n"
                        + "|   Returnable drink      1      2   18.8|\n"
                        + "|   Snack                 4     26   34.5|\n",
                SalesReport.table("Kind", SalesReport.byKind(SALES)).toString());
    }

    @Test
    void aSaleAtMidnightIsOfTheNewDayAndADayWithoutSalesHasNoRow() {
        assertEquals(
                "|   Day         Sales  Units  Total|\n"
                        + "|   2026-06-12      3     15   37.8|\n"
                        + "|   2026-06-13      3     21   32.5|\n"
                        + "|   2026-06-15      3     14    312|\n",
                SalesReport.table("Day", SalesReport.byDay(SALES)).toString());
    }

    @Test
    void theLargestSalesOfTheSameTotalStayInTheOrderTheyWereMade() {
        assertEquals(
                Arrays.asList("Whisky", "Litrão Gelado", "Corote"), products(largest(SALES, 3)));
        assertEquals(
                Arrays.asList("Pastel de Vento", "Ovo Colorido"),
                products(largest(SALES, 7)).subList(5, 7));
    }

    @Test
    void askingForMoreSalesThanThereAreGivesAllOfThemAndForNoneIsRefused() {
        assertEquals(9, largest(SALES, 10).size());
        assertEquals(Collections.emptyList(), largest(Collections.emptyList(), 1));
        assertThrows(InvalidQuantityException.class, () -> largest(SALES, 0));
    }

    private static List<Sale> largest(List<Sale> sales, int count) {
        return SalesReport.largest(sales, count);
    }

    private static List<String> products(List<Sale> sales) {
        return sales.stream().map(Sale::product).collect(Collectors.toList());
    }

    @Test
    void theProductsWithoutASaleStartWithTheMostMoneyInStockAndSkipTheOnesThatRanOut() {
        List<Product> products =
                Arrays.asList(
                        new Snack("Rosca de Ar", "air", 30, Money.of("2")),
                        new Drink("Corote", "100", 500, 150, Money.of("1.5")),
                        new Snack("Bolinho Esquecido", "cod", 15, Money.of("4")),
                        new Snack("Pão Acabado", "nothing", 0, Money.of("99")),
                        new Drink("Vinho da Visita", "12", 750, 3, Money.of("21.99")));

        assertEquals(
                "|   Kind   Product            Unit price  In stock  Worth|\n"
                        + "|   Drink  Vinho da Visita         21.99         3  65.97|\n"
                        + "|   Snack  Bolinho Esquecido           4        15     60|\n"
                        + "|   Snack  Rosca de Ar                 2        30     60|\n",
                SalesReport.stockTable(SalesReport.neverSold(SALES, products)).toString());
    }

    @Test
    void withoutSalesTheReportsAreEmptyAndEveryProductInStockIsWaiting() {
        List<Sale> none = Collections.emptyList();
        Product corote = new Drink("Corote", "100", 500, 150, Money.of("1.5"));

        assertTrue(SalesReport.byProduct(none).isEmpty());
        assertTrue(SalesReport.byProductInALoop(none).isEmpty());
        assertTrue(SalesReport.byKind(none).isEmpty());
        assertTrue(SalesReport.byDay(none).isEmpty());
        assertEquals(
                Collections.singletonList(corote),
                SalesReport.neverSold(none, Collections.singletonList(corote)));
    }

    /** The loop, the stream and the parallel stream give the same rows in the same order. */
    @Test
    void theLoopTheStreamAndTheParallelStreamAgree() {
        assertFormsAgree(SALES);
        for (int seed = 0; seed < 200; seed++) {
            assertFormsAgree(drawnSales(new Random(seed)));
        }
        assertFormsAgree(ReportTimes.sales(20_000));
    }

    private static void assertFormsAgree(List<Sale> sales) {
        String loop = ReportTimes.describe(SalesReport.byProductInALoop(sales));
        assertEquals(loop, ReportTimes.describe(SalesReport.byProduct(sales)));
        assertEquals(loop, ReportTimes.describe(SalesReport.byProduct(sales.parallelStream())));
    }

    /** Few names and small totals, so that ties are common, and names that change their kind. */
    private static List<Sale> drawnSales(Random random) {
        List<Sale> sales = new ArrayList<>();
        int count = random.nextInt(400);
        for (int i = 0; i < count; i++) {
            sales.add(
                    sale(
                            1 + random.nextInt(30),
                            random.nextInt(24),
                            random.nextInt(60),
                            random.nextBoolean() ? "Drink" : "Snack",
                            "Product " + random.nextInt(40),
                            1 + random.nextInt(5),
                            random.nextInt(4) + "." + random.nextInt(100)));
        }
        return sales;
    }

    @Test
    void aNameSoldUnderTwoKindsIsOneRowWithTheKindOfTheFirstSale() {
        List<Sale> sales =
                Arrays.asList(
                        sale(1, 9, 0, "Snack", "Sopa de Ontem", 1, "2"),
                        sale(2, 9, 0, "Drink", "Sopa de Ontem", 1, "3"));

        assertEquals("Snack|Sopa de Ontem|2|2|5\n", rows(sales));
        Collections.reverse(sales);
        assertEquals("Drink|Sopa de Ontem|2|2|5\n", rows(sales));
    }

    private static String rows(List<Sale> sales) {
        return ReportTimes.describe(SalesReport.byProduct(sales));
    }

    /** However the sales are grouped, the groups add up to the same sales, units and money. */
    @Test
    void everyGroupingAddsUpToTheWhole() {
        for (int seed = 0; seed < 50; seed++) {
            List<Sale> sales = drawnSales(new Random(seed));
            Totals everything = sales.stream().collect(Totals.ofSales());

            assertSameTotals(
                    everything,
                    SalesReport.byKind(sales).values().stream().reduce(Totals.NONE, Totals::plus));
            assertSameTotals(
                    everything,
                    SalesReport.byDay(sales).values().stream().reduce(Totals.NONE, Totals::plus));
            assertEquals(
                    everything.total(),
                    SalesReport.byProduct(sales).stream()
                            .map(ProductTotal::total)
                            .reduce(Money.ZERO, Money::plus));
        }
    }

    private static void assertSameTotals(Totals expected, Totals actual) {
        assertEquals(expected.sales(), actual.sales());
        assertEquals(expected.units(), actual.units());
        assertEquals(expected.total(), actual.total());
    }

    /**
     * Adding in double gives 0.9999999999999999 for the first, and loses the cent of the second.
     */
    @Test
    void theSumsOfMoneyAreExact() {
        List<Sale> dimes =
                IntStream.range(0, 10)
                        .mapToObj(i -> sale(1, 9, i, "Snack", "Bala", 1, "0.1"))
                        .collect(Collectors.toList());
        List<Sale> fortune =
                Arrays.asList(
                        sale(1, 9, 0, "Drink", "Whisky", 1, "900000000000000000"),
                        sale(1, 9, 1, "Snack", "Bala", 1, "0.01"));

        assertEquals(Money.of("1"), dimes.stream().collect(Totals.ofSales()).total());
        assertEquals(Money.of("1"), SalesReport.byProduct(dimes).get(0).total());
        assertEquals(
                Money.of("900000000000000000.01"),
                fortune.stream().collect(Totals.ofSales()).total());
    }

    /** The reports work on a list that refuses any change, and the sales keep their order. */
    @Test
    void theReportsChangeNothing() {
        List<Sale> before = new ArrayList<>(SALES);

        SalesReport.byProduct(SALES);
        SalesReport.byProductInALoop(SALES);
        SalesReport.largest(SALES, 3);

        assertEquals(before, SALES);
    }

    /** The comparison of times runs to its end: one row per size, after a check of every result. */
    @Test
    void theTimesHaveARowForEachNumberOfSales() throws Exception {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();

        ReportTimes.print(new PrintStream(bytes, true, "UTF-8"), new int[] {10, 2_000}, 3);

        String[] lines = bytes.toString("UTF-8").split("\\R");
        assertEquals(3, lines.length);
        assertTrue(lines[1].matches(" *10( +[0-9.]+ us){3}"), lines[1]);
        assertTrue(lines[2].matches(" *2000( +[0-9.]+ us){3}"), lines[2]);
    }
}
