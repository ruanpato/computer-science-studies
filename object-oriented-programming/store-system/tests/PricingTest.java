import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.List;

/** Each kind of product priced through the Priced interface: one call, a rule per class. */
class PricingTest {
    private static final double CENT = 1e-9;

    private final Priced drink = new Drink("Corote", "100", 500, 150, 1.5);
    private final Priced returnable =
            new ReturnableDrink("Litrão Estupidamente Gelado", "4.7", 1000, 48, 8.9, 1.5);
    private final Priced snack = new Snack("Pastel de Vento", "air", 30, 2.0);

    @Test
    void aDrinkCostsItsUnitPriceTimesTheQuantity() {
        assertEquals(4.5, drink.priceFor(3), CENT);
        assertEquals("unit price", drink.pricingRule());
    }

    @Test
    void aReturnableDrinkAddsTheDepositOfEachBottle() {
        assertEquals(3 * 8.9 + 3 * 1.5, returnable.priceFor(3), CENT);
        assertEquals("plus 1.5 deposit a bottle", returnable.pricingRule());
    }

    @Test
    void aSnackGivesEveryThirdOneAway() {
        assertEquals(2.0, snack.priceFor(1), CENT);
        assertEquals(4.0, snack.priceFor(2), CENT);
        assertEquals(4.0, snack.priceFor(3), CENT);
        assertEquals(10.0, snack.priceFor(7), CENT);
        assertEquals("3 for the price of 2", snack.pricingRule());
    }

    @Test
    void theSameCallGivesThreeTotalsForTheSameQuantity() {
        List<Priced> items = Arrays.asList(drink, returnable, snack);
        double[] totals = new double[items.size()];
        for (int i = 0; i < items.size(); i++) {
            totals[i] = items.get(i).priceFor(3);
        }
        assertEquals(4.5, totals[0], CENT);
        assertEquals(31.2, totals[1], CENT);
        assertEquals(4.0, totals[2], CENT);
    }

    @Test
    void theSnackRuleMatchesCountingTheSnacksOneByOne() {
        Snack coxinha = new Snack("Coxinha de Ontem", "yesterday's chicken", 12, 3.5);
        for (int quantity = 0; quantity <= 100; quantity++) {
            double paid = 0;
            for (int snack = 1; snack <= quantity; snack++) {
                if (snack % 3 != 0) {
                    paid += coxinha.unitPrice();
                }
            }
            assertEquals(paid, coxinha.priceFor(quantity), CENT, "quantity " + quantity);
        }
    }

    @Test
    void noKindChargesForNothingOrChargesLessForMore() {
        for (Priced item : Arrays.asList(drink, returnable, snack)) {
            assertEquals(0.0, item.priceFor(0), CENT);
            for (int quantity = 1; quantity <= 50; quantity++) {
                assertTrue(
                        item.priceFor(quantity) >= item.priceFor(quantity - 1),
                        item.pricingRule() + " at " + quantity);
            }
        }
    }

    @Test
    void aSaleTakesTheStockAndChargesByTheRuleOfTheKind() throws InsufficientStockException {
        Product pastel = new Snack("Pastel de Vento", "air", 30, 2.0);

        double total = pastel.sell(3);

        assertEquals(4.0, total, CENT);
        assertEquals(27, pastel.stock());
    }
}
