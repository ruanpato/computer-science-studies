import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

/** Each rule of the products and of the catalog, broken once: the exception and the state after. */
class ProductErrorsTest {

    private static Catalog catalogOf(Product... products) throws DuplicateProductException {
        Catalog catalog = new Catalog();
        for (Product product : products) {
            catalog.add(product);
        }
        return catalog;
    }

    @Test
    void aBlankNameIsRefused() {
        InvalidNameException e =
                assertThrows(
                        InvalidNameException.class,
                        () -> new Drink(" ", "5", 350, 10, Money.of("2")));
        assertEquals("The name of a product cannot be blank.", e.getMessage());
        assertThrows(InvalidNameException.class, () -> new Snack(null, "air", 1, Money.of("1")));
        assertThrows(InvalidNameException.class, () -> new Snack("Bolinho", "", 1, Money.of("1")));
    }

    @Test
    void aNegativeOrEnormousPriceIsRefused() {
        InvalidPriceException e =
                assertThrows(
                        InvalidPriceException.class,
                        () -> new Snack("Bolinho", "cod", 5, Money.of("-2")));
        assertEquals("The price must be a number of 0 or more, not -2.0.", e.getMessage());
        InvalidPriceException enormous =
                assertThrows(
                        InvalidPriceException.class,
                        () -> new Drink("Corote", "100", 500, 150, Money.of("1000000000000")));
        assertEquals(
                "The price must be below 1000000000000, not 1000000000000.0.",
                enormous.getMessage());
    }

    @Test
    void aNegativeDepositIsRefused() {
        InvalidPriceException e =
                assertThrows(
                        InvalidPriceException.class,
                        () ->
                                new ReturnableDrink(
                                        "Tubaína Cara",
                                        "0",
                                        600,
                                        10,
                                        Money.of("3.0"),
                                        Money.of("-1")));
        assertEquals("The deposit must be a number of 0 or more, not -1.0.", e.getMessage());
    }

    @Test
    void aNegativeStockOrAnEmptyBottleIsRefused() {
        InvalidQuantityException stock =
                assertThrows(
                        InvalidQuantityException.class,
                        () -> new Snack("Bolinho", "cod", -1, Money.of("2")));
        assertEquals("The stock must be 0 or more, not -1.", stock.getMessage());
        InvalidQuantityException volume =
                assertThrows(
                        InvalidQuantityException.class,
                        () -> new Drink("Vinho de Garrafão", "12", 0, 5, Money.of("20")));
        assertEquals("The volume must be a number greater than 0, not 0.0.", volume.getMessage());
    }

    @Test
    void theRulesOfTheValuesAreUncheckedAndTheFailuresOfTheStoreAreChecked() {
        assertEquals(IllegalArgumentException.class, InvalidValueException.class.getSuperclass());
        assertEquals(InvalidValueException.class, InvalidPriceException.class.getSuperclass());
        assertEquals(InvalidValueException.class, InvalidQuantityException.class.getSuperclass());
        assertEquals(InvalidValueException.class, InvalidNameException.class.getSuperclass());
        assertEquals(Exception.class, StoreException.class.getSuperclass());
        assertEquals(StoreException.class, UnknownProductException.class.getSuperclass());
        assertEquals(StoreException.class, DuplicateProductException.class.getSuperclass());
        assertEquals(StoreException.class, InsufficientStockException.class.getSuperclass());
    }

    @Test
    void aSaleOfNothingOrOfLessThanNothingChangesNoStock() {
        Product corote = new Drink("Corote", "100", 500, 150, Money.of("1.5"));

        assertThrows(InvalidQuantityException.class, () -> corote.sell(0));
        assertThrows(InvalidQuantityException.class, () -> corote.sell(-3));

        assertEquals(150, corote.stock());
    }

    @Test
    void aSaleLargerThanTheStockChangesNoStock() {
        Product corote = new Drink("Corote", "100", 500, 150, Money.of("1.5"));

        InsufficientStockException e =
                assertThrows(InsufficientStockException.class, () -> corote.sell(151));

        assertEquals(150, e.available());
        assertEquals(151, e.requested());
        assertEquals("Only 150 of Corote in stock, and 151 requested.", e.getMessage());
        assertEquals(150, corote.stock());
    }

    @Test
    void theWholeStockCanBeSold() throws InsufficientStockException {
        Product coxinha = new Snack("Coxinha de Ontem", "yesterday's chicken", 12, Money.of("3.5"));

        coxinha.sell(12);

        assertEquals(0, coxinha.stock());
        assertThrows(InsufficientStockException.class, () -> coxinha.sell(1));
        assertEquals(0, coxinha.stock());
    }

    @Test
    void aRestockOfNothingOrPastTheLargestStockChangesNoStock() {
        Product corote = new Drink("Corote", "100", 500, 150, Money.of("1.5"));

        assertThrows(InvalidQuantityException.class, () -> corote.restock(0));
        assertThrows(InvalidQuantityException.class, () -> corote.restock(-5));
        assertThrows(InvalidQuantityException.class, () -> corote.restock(Integer.MAX_VALUE));

        assertEquals(150, corote.stock());
    }

    @Test
    void aNegativeQuantityHasNoPriceForAnyKind() {
        Priced[] items = {
            new Drink("Corote", "100", 500, 150, Money.of("1.5")),
            new ReturnableDrink(
                    "Litrão Estupidamente Gelado",
                    "4.7",
                    1000,
                    48,
                    Money.of("8.9"),
                    Money.of("1.5")),
            new Snack("Pastel de Vento", "air", 30, Money.of("2.0")),
        };
        for (Priced item : items) {
            assertThrows(InvalidQuantityException.class, () -> item.priceFor(-1));
        }
    }

    @Test
    void anUnknownNameIsReported() throws DuplicateProductException {
        Catalog catalog = catalogOf(new Drink("Corote", "100", 500, 150, Money.of("1.5")));

        UnknownProductException e =
                assertThrows(UnknownProductException.class, () -> catalog.find("Água"));

        assertEquals("Água", e.name());
        assertEquals("No product is named Água. Option 4 lists the products.", e.getMessage());
    }

    @Test
    void aNameAlreadyTakenLeavesTheCatalogAsItWas() throws Exception {
        Product pastel = new Snack("Pastel de Vento", "air", 30, Money.of("2.0"));
        Catalog catalog = catalogOf(pastel);

        DuplicateProductException e =
                assertThrows(
                        DuplicateProductException.class,
                        () ->
                                catalog.add(
                                        new Snack("Pastel de Vento", "beef", 10, Money.of("3.0"))));

        assertEquals("Pastel de Vento", e.name());
        assertEquals(1, catalog.products().size());
        assertSame(pastel, catalog.find("Pastel de Vento"));
    }

    @Test
    void theListOfTheCatalogCannotBeChangedFromOutside() throws DuplicateProductException {
        Catalog catalog = catalogOf(new Drink("Corote", "100", 500, 150, Money.of("1.5")));

        assertThrows(
                UnsupportedOperationException.class,
                () ->
                        catalog.products()
                                .add(new Snack("Ovo Colorido", "a mystery", 24, Money.of("1.25"))));
        assertEquals(1, catalog.products().size());
    }

    @Test
    void theSampleStoreBuildsWithoutErrors() {
        assertEquals(7, SampleStore.create().catalog().products().size());
    }
}
