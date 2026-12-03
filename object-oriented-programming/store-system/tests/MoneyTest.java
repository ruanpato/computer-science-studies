import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

/** Amounts of money: exact sums, two ways of writing them and the texts that are not amounts. */
class MoneyTest {

    @Test
    void tenTimesTenCentsIsExactlyOne() {
        double binary = 0;
        Money decimal = Money.ZERO;
        for (int i = 0; i < 10; i++) {
            binary += 0.1;
            decimal = decimal.plus(Money.of("0.1"));
        }

        assertNotEquals(1.0, binary);
        assertEquals(Money.of("1"), decimal);
        assertEquals(decimal, Money.of("0.1").times(10));
    }

    @Test
    void aPercentageIsRoundedToTheNearestCentAndHalfACentGoesUp() {
        assertEquals(Money.of("17.59"), Money.of("21.99").percent(80)); // 17.592
        assertEquals(Money.of("0.03"), Money.of("0.05").percent(50)); // 0.025
        assertEquals(Money.of("21.99"), Money.of("21.99").percent(100));
        assertEquals(Money.ZERO, Money.of("21.99").percent(0));
    }

    @Test
    void theCentsCanBeTakenOffAndAnAmountSubtracted() {
        assertEquals(Money.of("21"), Money.of("21.99").withoutCents());
        assertEquals(Money.ZERO, Money.of("0.99").withoutCents());
        assertEquals(Money.of("0.1"), Money.of("0.3").minus(Money.of("0.2")));
    }

    @Test
    void theSameAmountWrittenInTwoWaysIsOneAmount() {
        assertEquals(Money.of("2"), Money.of("2.00"));
        assertEquals(Money.of("2").hashCode(), Money.of("2.00").hashCode());
        assertEquals(Money.of("200"), Money.of("2e2"));
        assertTrue(Money.of("9.99").compareTo(Money.of("10")) < 0);
    }

    @Test
    void theDecimalFormIsReadBackAndTheMenuFormIsShort() {
        String[][] forms = {
            {"0", "0.0", "0"},
            {"2.00", "2.0", "2"},
            {"1.5", "1.5", "1.5"},
            {"21.99", "21.99", "21.99"},
            {"0.05", "0.05", "0.05"},
            {"10000000", "10000000.0", "10000000"},
        };
        for (String[] form : forms) {
            Money money = Money.of(form[0]);
            assertEquals(form[1], money.decimal());
            assertEquals(form[2], money.toString());
            assertEquals(money, Money.of(money.decimal()));
        }
    }

    @Test
    void aTextThatIsNotAnAmountIsRefused() {
        for (String text : new String[] {"", "free", "1,5", "NaN", "0.001", "1e-999999999"}) {
            assertThrows(InvalidPriceException.class, () -> Money.of(text), text);
        }
        assertThrows(InvalidPriceException.class, () -> Money.of(new BigDecimal("1e999999999")));
    }
}
