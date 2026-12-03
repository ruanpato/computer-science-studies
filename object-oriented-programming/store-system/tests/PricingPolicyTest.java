import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.List;

/**
 * The prices of the day: each policy with each kind of product, and the store that changes them.
 */
class PricingPolicyTest {
    private final PricingPolicy regular = new RegularPrices();
    private final PricingPolicy happyHour = new PercentOff("Happy hour", 20);
    private final PricingPolicy noCoins = new NoCoins();
    private final List<PricingPolicy> policies = Arrays.asList(regular, happyHour, noCoins);

    private final Product drink = new Drink("Vinho", "11,5", 750, 41, Money.of("21.99"));
    private final Product returnable =
            new ReturnableDrink("Litrão", "4.7", 1000, 48, Money.of("8.9"), Money.of("1.5"));
    private final Product snack = new Snack("Coxinha de Ontem", "chicken", 12, Money.of("3.5"));
    private final List<Product> products = Arrays.asList(drink, returnable, snack);

    private final Store store = new Store(new Company("Bodega do Joãozin", "none", "none"));

    @BeforeEach
    void stockTheStore() throws DuplicateProductException {
        for (Product product : products) {
            store.catalog().add(product);
        }
    }

    /** A policy that gives any item the total and the rule given. */
    private static PricingPolicy fixed(Money total, String rule) {
        return new PricingPolicy() {
            @Override
            public String title() {
                return "Fixed";
            }

            @Override
            public Money priceFor(Priced item, int quantity) {
                return total;
            }

            @Override
            public String ruleFor(Priced item, int quantity) {
                return rule;
            }
        };
    }

    @Test
    void regularPricesAreTheRuleOfEachKind() {
        for (Product product : products) {
            assertEquals(product.priceFor(3), regular.priceFor(product, 3));
            assertEquals(product.pricingRule(), regular.ruleFor(product, 3));
        }
    }

    @Test
    void aPercentageOffIsTakenFromWhatTheKindChargesAndNotFromTheDeposit() {
        assertEquals(Money.of("52.78"), happyHour.priceFor(drink, 3)); // 80% of 65.97
        assertEquals(Money.of("25.86"), happyHour.priceFor(returnable, 3)); // 80% of 26.7, plus 4.5
        assertEquals(Money.of("5.6"), happyHour.priceFor(snack, 3)); // 80% of two of them
        assertEquals("20% off, unit price", happyHour.ruleFor(drink, 3));
        assertEquals("20% off, plus 1.5 deposit a bottle", happyHour.ruleFor(returnable, 3));
        assertEquals("20% off, 3 for the price of 2", happyHour.ruleFor(snack, 3));
    }

    @Test
    void withoutCoinsOnlyATotalOfOneOrMoreLosesItsCents() {
        Product gum = new Snack("Chiclete Mascado", "regret", 9, Money.of("0.45"));

        assertEquals(Money.of("65"), noCoins.priceFor(drink, 3));
        assertEquals(Money.of("31"), noCoins.priceFor(returnable, 3));
        assertEquals(Money.of("7"), noCoins.priceFor(snack, 3));
        assertEquals(Money.of("0.9"), noCoins.priceFor(gum, 2));
        assertEquals(Money.of("1"), noCoins.priceFor(gum, 4)); // pays 3, 1.35
        assertEquals("unit price, cents dropped", noCoins.ruleFor(drink, 3));
        assertEquals("3 for the price of 2", noCoins.ruleFor(snack, 3));
        assertEquals("3 for the price of 2", noCoins.ruleFor(gum, 2));
    }

    @Test
    void noPolicyChargesForNothingChargesLessForMoreOrChargesMoreThanTheRegularPrices() {
        for (PricingPolicy policy : policies) {
            for (Product product : products) {
                assertEquals(Money.ZERO, policy.priceFor(product, 0));
                for (int quantity = 1; quantity <= 200; quantity++) {
                    Money total = policy.priceFor(product, quantity);
                    String where = policy.title() + ", " + quantity + " of " + product.name();
                    assertTrue(total.compareTo(policy.priceFor(product, quantity - 1)) >= 0, where);
                    assertTrue(total.compareTo(product.priceFor(quantity)) <= 0, where);
                }
            }
        }
    }

    @Test
    void aPolicyPricesAnythingThatIsPricedAndNotOnlyTheKindsOfTheStore() {
        Priced haircut = () -> Money.of("25.5");

        assertEquals(Money.of("40.8"), happyHour.priceFor(haircut, 2));
        assertEquals(Money.of("51"), noCoins.priceFor(haircut, 2));
    }

    @Test
    void thePricesChangeWhileTheStoreIsOpenAndTheSalesAlreadyMadeStay() throws StoreException {
        assertTrue(store.prices() instanceof RegularPrices);
        Sale before = store.sell("Vinho", 1);
        store.changePrices(happyHour);
        Sale during = store.sell("Vinho", 1);
        store.changePrices(noCoins);
        Sale after = store.sell("Vinho", 1);

        assertEquals(Money.of("21.99"), before.total());
        assertEquals("unit price", before.rule());
        assertEquals(Money.of("17.59"), during.total());
        assertEquals("20% off, unit price", during.rule());
        assertEquals(Money.of("21"), after.total());
        assertEquals("unit price, cents dropped", after.rule());
        assertEquals(Arrays.asList(before, during, after), store.sales());
        assertEquals(38, drink.stock());
    }

    @Test
    void thePriceTableFollowsThePricesGiven() {
        String table = PriceList.table(products, 3, happyHour).toString();

        assertTrue(table.contains("Vinho             20% off, unit price"), table);
        assertTrue(table.contains("plus 1.5 deposit a bottle  25.86|"), table);
        assertEquals(
                PriceList.table(products, 3).toString(),
                PriceList.table(products, 3, regular).toString());
    }

    @Test
    void aRefusedSaleSaysTheSameWhateverThePrices() {
        for (PricingPolicy policy : policies) {
            store.changePrices(policy);
            InvalidValueException e =
                    assertThrows(InvalidQuantityException.class, () -> store.sell("Vinho", -1));
            assertEquals("The quantity to sell must be 1 or more, not -1.", e.getMessage());
            assertThrows(InsufficientStockException.class, () -> store.sell("Vinho", 42));
        }
        assertEquals(41, drink.stock());
        assertTrue(store.sales().isEmpty());
    }

    @Test
    void aPolicyWithANegativeTotalOrWithoutARuleSellsNothing() {
        store.changePrices(fixed(Money.of("-1"), "paid to take it away"));
        assertThrows(InvalidPriceException.class, () -> store.sell("Vinho", 1));
        store.changePrices(fixed(Money.of("1"), " "));
        assertThrows(InvalidNameException.class, () -> store.sell("Vinho", 1));
        assertThrows(NullPointerException.class, () -> store.changePrices(null));

        assertEquals(41, drink.stock());
        assertTrue(store.sales().isEmpty());
    }

    @Test
    void aPercentageOffIsBetweenOneAndAHundredAndHasAName() {
        assertEquals(Money.ZERO, new PercentOff("Closing down", 100).priceFor(drink, 1));
        assertEquals(Money.of("4.5"), new PercentOff("Closing down", 100).priceFor(returnable, 3));
        assertThrows(InvalidQuantityException.class, () -> new PercentOff("Nothing", 0));
        assertThrows(InvalidQuantityException.class, () -> new PercentOff("Too much", 101));
        assertThrows(InvalidNameException.class, () -> new PercentOff(" ", 10));
    }
}
