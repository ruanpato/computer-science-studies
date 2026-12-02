import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.List;

/** Each kind of product priced through the Priced interface: one call, a rule per class. */
class PricingTest {
    private final Priced drink = new Drink("Corote", "100", 500, 150, Money.of("1.5"));
    private final Priced returnable =
            new ReturnableDrink(
                    "Litrão Estupidamente Gelado",
                    "4.7",
                    1000,
                    48,
                    Money.of("8.9"),
                    Money.of("1.5"));
    private final Priced snack = new Snack("Pastel de Vento", "air", 30, Money.of("2.0"));

    @Test
    void aDrinkCostsItsUnitPriceTimesTheQuantity() {
        assertEquals(Money.of("4.5"), drink.priceFor(3));
        assertEquals("unit price", drink.pricingRule());
    }

    @Test
    void aReturnableDrinkAddsTheDepositOfEachBottle() {
        assertEquals(Money.of("31.2"), returnable.priceFor(3));
        assertEquals("plus 1.5 deposit a bottle", returnable.pricingRule());
    }

    @Test
    void aSnackGivesEveryThirdOneAway() {
        assertEquals(Money.of("2.0"), snack.priceFor(1));
        assertEquals(Money.of("4.0"), snack.priceFor(2));
        assertEquals(Money.of("4.0"), snack.priceFor(3));
        assertEquals(Money.of("10.0"), snack.priceFor(7));
        assertEquals("3 for the price of 2", snack.pricingRule());
    }

    @Test
    void theSameCallGivesThreeTotalsForTheSameQuantity() {
        List<Priced> items = Arrays.asList(drink, returnable, snack);
        Money[] totals = new Money[items.size()];
        for (int i = 0; i < items.size(); i++) {
            totals[i] = items.get(i).priceFor(3);
        }
        assertEquals(Money.of("4.5"), totals[0]);
        assertEquals(Money.of("31.2"), totals[1]);
        assertEquals(Money.of("4.0"), totals[2]);
    }

    @Test
    void theSnackRuleMatchesCountingTheSnacksOneByOne() {
        Snack coxinha = new Snack("Coxinha de Ontem", "yesterday's chicken", 12, Money.of("3.5"));
        for (int quantity = 0; quantity <= 100; quantity++) {
            Money paid = Money.ZERO;
            for (int snack = 1; snack <= quantity; snack++) {
                if (snack % 3 != 0) {
                    paid = paid.plus(coxinha.unitPrice());
                }
            }
            assertEquals(paid, coxinha.priceFor(quantity), "quantity " + quantity);
        }
    }

    @Test
    void noKindChargesForNothingOrChargesLessForMore() {
        for (Priced item : Arrays.asList(drink, returnable, snack)) {
            assertEquals(Money.of("0.0"), item.priceFor(0));
            for (int quantity = 1; quantity <= 50; quantity++) {
                assertTrue(
                        item.priceFor(quantity).compareTo(item.priceFor(quantity - 1)) >= 0,
                        item.pricingRule() + " at " + quantity);
            }
        }
    }

    @Test
    void aSaleTakesTheStockAndChargesByTheRuleOfTheKind() throws InsufficientStockException {
        Product pastel = new Snack("Pastel de Vento", "air", 30, Money.of("2.0"));

        Money total = pastel.sell(3);

        assertEquals(Money.of("4.0"), total);
        assertEquals(27, pastel.stock());
    }
}
