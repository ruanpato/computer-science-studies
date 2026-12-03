import java.math.BigDecimal;
import java.math.RoundingMode;
import java.text.DecimalFormat;
import java.text.DecimalFormatSymbols;
import java.util.Locale;

/**
 * An amount of money, kept in decimal with two decimals, so that sums and products of amounts are
 * exact: ten times 0.1 is 1. Only {@link #percent} rounds. An amount never changes; an operation
 * returns a new one.
 */
final class Money implements Comparable<Money> {
    static final Money ZERO = new Money(BigDecimal.ZERO);

    private static final int DECIMALS = 2;

    /** More digits than any sale can reach; a number typed with more of them is refused. */
    private static final int LARGEST_INTEGER_DIGITS = 30;

    private final BigDecimal amount;

    private Money(BigDecimal amount) {
        this.amount = amount.setScale(DECIMALS, RoundingMode.UNNECESSARY);
    }

    /**
     * The amount written in {@code text} with a decimal point or without one, such as "8.9".
     *
     * @throws InvalidPriceException if the text is not a number, or has more than two decimals
     */
    static Money of(String text) {
        try {
            return of(new BigDecimal(text));
        } catch (NumberFormatException e) {
            throw notAnAmount(text);
        }
    }

    /**
     * The amount with the value given.
     *
     * @throws InvalidPriceException if the value has more than two decimals
     */
    static Money of(BigDecimal value) {
        BigDecimal shortest = value.stripTrailingZeros();
        if (shortest.scale() > DECIMALS
                || (long) shortest.precision() - shortest.scale() > LARGEST_INTEGER_DIGITS) {
            throw notAnAmount(value.toString());
        }
        return new Money(shortest);
    }

    private static InvalidPriceException notAnAmount(String text) {
        return new InvalidPriceException(
                "amount of money", "a number with at most two decimals", text);
    }

    Money plus(Money other) {
        return new Money(amount.add(other.amount));
    }

    Money minus(Money other) {
        return new Money(amount.subtract(other.amount));
    }

    Money times(int quantity) {
        return new Money(amount.multiply(BigDecimal.valueOf(quantity)));
    }

    /** The percentage given of the amount, rounded to the nearest cent, and half a cent up. */
    Money percent(int percentage) {
        return new Money(
                amount.multiply(BigDecimal.valueOf(percentage))
                        .movePointLeft(2)
                        .setScale(DECIMALS, RoundingMode.HALF_UP));
    }

    /** The amount without its cents: 21.99 becomes 21. */
    Money withoutCents() {
        return new Money(amount.setScale(0, RoundingMode.DOWN));
    }

    /**
     * The amount with at least one decimal: "2.0", "1.5", "21.99". {@link #of(String)} reads it
     * back.
     */
    String decimal() {
        String text = amount.toPlainString();
        return text.endsWith("0") ? text.substring(0, text.length() - 1) : text;
    }

    /** The amount as the menus print it: up to two decimals, without trailing zeros. */
    @Override
    public String toString() {
        return new DecimalFormat("0.##", DecimalFormatSymbols.getInstance(Locale.ROOT))
                .format(amount);
    }

    @Override
    public int compareTo(Money other) {
        return amount.compareTo(other.amount);
    }

    @Override
    public boolean equals(Object other) {
        return other instanceof Money && amount.equals(((Money) other).amount);
    }

    @Override
    public int hashCode() {
        return amount.hashCode();
    }
}
