import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.Scanner;

/** Lines that are not numbers, and the rules of customers, employees and the company. */
class InputAndPeopleTest {
    private final PrintStream standardOutput = System.out;
    private final ByteArrayOutputStream printed = new ByteArrayOutputStream();

    @BeforeEach
    void capturePrintedText() throws Exception {
        System.setOut(new PrintStream(printed, true, StandardCharsets.UTF_8.name()));
    }

    @AfterEach
    void restoreStandardOutput() {
        System.setOut(standardOutput);
    }

    private String printedText() throws Exception {
        return printed.toString(StandardCharsets.UTF_8.name());
    }

    @Test
    void aLineThatIsNotAWholeNumberIsDroppedAndTheNextOneIsRead() throws Exception {
        Scanner in = new Scanner("seis\n2.5\n6\n");

        assertEquals(6, Input.nextInt(in));
        assertEquals(
                "|\n|   Type a whole number, not \"seis\": |\n|   Type a whole number, not \"2.5\": ",
                printedText());
    }

    @Test
    void aLineThatIsNotANumberIsDroppedAndTheNextOneIsRead() throws Exception {
        Scanner in = new Scanner("barato demais\n2.5\n");

        assertEquals(2.5, Input.nextDouble(in), 1e-9);
        assertEquals("|\n|   Type a number, not \"barato demais\": ", printedText());
    }

    @Test
    void anAmountOfMoneyWithThreeDecimalsIsAskedForAgain() throws Exception {
        Scanner in = new Scanner("3.333\nNaN\n3.33\n");

        assertEquals(Money.of("3.33"), Input.nextMoney(in));
        assertEquals(
                "|\n|   The amount of money must be a number with at most two decimals, not 3.333."
                        + " Type it again: |\n|   Type a number, not \"NaN\": ",
                printedText());
    }

    @Test
    void theDecimalPointIsTheSameOnAComputerInPortuguese() throws Exception {
        Locale before = Locale.getDefault();
        Locale.setDefault(new Locale.Builder().setLanguage("pt").setRegion("BR").build());
        try {
            byte[] typed = "8.9\n600.5\n".getBytes(StandardCharsets.UTF_8);
            Scanner in = Input.from(new ByteArrayInputStream(typed));

            Money price = Input.nextMoney(in);

            assertEquals(Money.of("8.9"), price);
            assertEquals(600.5, Input.nextDouble(in), 1e-9);
            assertEquals("8.9", price.toString());
            assertEquals("", printedText());
        } finally {
            Locale.setDefault(before);
        }
    }

    @Test
    void aNumberIsReadWithoutAMessage() throws Exception {
        assertEquals(1938, Input.nextInt(new Scanner("1938\n")));
        assertEquals("", printedText());
    }

    @Test
    void aCustomerNeedsAName() {
        InvalidNameException e =
                assertThrows(
                        InvalidNameException.class, () -> new Customer("", "none", true, "none"));
        assertEquals("The name of a customer cannot be blank.", e.getMessage());
    }

    @Test
    void aRefusedEmployeeTakesNoId() {
        int next = Employee.employeeIdSequence;

        InvalidPriceException e =
                assertThrows(
                        InvalidPriceException.class,
                        () ->
                                new Employee(
                                        "Bia",
                                        "Caixa",
                                        "none",
                                        "none",
                                        Money.of("-100"),
                                        "01/02/2003"));
        assertThrows(
                InvalidNameException.class,
                () -> new Employee(" ", "Caixa", "none", "none", Money.of("2500"), "01/02/2003"));

        assertEquals("The salary must be a number of 0 or more, not -100.0.", e.getMessage());
        assertEquals(next, Employee.employeeIdSequence);
    }

    @Test
    void aCompanyNeedsATradeName() {
        assertThrows(InvalidNameException.class, () -> new Company("  ", "none", "none"));
    }
}
