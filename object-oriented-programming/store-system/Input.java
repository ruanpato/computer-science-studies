import java.util.InputMismatchException;
import java.util.Scanner;

/**
 * Reads what is typed at the console. When a line is not a number of the kind asked for, it says
 * so, drops the line and reads the next one, so that the menus go on.
 */
final class Input {
    private Input() {}

    /** The line typed after a number: what is left of the line of the number is dropped. */
    static String lineAfterNumber(Scanner in) {
        in.nextLine();
        return in.nextLine();
    }

    /** The next whole number typed. */
    static int nextInt(Scanner in) {
        while (true) {
            try {
                return in.nextInt();
            } catch (InputMismatchException e) {
                System.out.print(
                        "|\n|   Type a whole number, not \"" + in.nextLine().trim() + "\": ");
            }
        }
    }

    /** The next number typed, with a decimal point or without one. */
    static double nextDouble(Scanner in) {
        while (true) {
            try {
                return in.nextDouble();
            } catch (InputMismatchException e) {
                System.out.print("|\n|   Type a number, not \"" + in.nextLine().trim() + "\": ");
            }
        }
    }

    /** The next amount of money typed, with a decimal point or without one. */
    static Money nextMoney(Scanner in) {
        while (true) {
            try {
                return Money.of(in.nextBigDecimal());
            } catch (InputMismatchException e) {
                System.out.print("|\n|   Type a number, not \"" + in.nextLine().trim() + "\": ");
            } catch (InvalidPriceException e) {
                in.nextLine();
                System.out.print("|\n|   " + e.getMessage() + " Type it again: ");
            }
        }
    }
}
