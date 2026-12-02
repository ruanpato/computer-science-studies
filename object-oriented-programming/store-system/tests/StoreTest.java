import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;

import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;

class StoreTest {
    private final InputStream standardInput = System.in;

    @AfterEach
    void restoreStandardInput() {
        System.setIn(standardInput);
    }

    @Test
    void addingACustomerLeavesTheOtherCustomersAsTheyWere() {
        String typed = "\nMaria\nnone\n+1-555-012-3456\n1\n";
        System.setIn(new ByteArrayInputStream(typed.getBytes(StandardCharsets.UTF_8)));
        Customer coltrane = new Customer("Coltrane", "none", true, "+1-001-709-1967");

        Customer maria = coltrane.addCustomer(new ArrayList<>());

        assertEquals("+1-001-709-1967", coltrane.customerPhone);
        assertEquals("Maria", maria.customerName);
        assertEquals("+1-555-012-3456", maria.customerPhone);
    }

    @Test
    void aDrinkCanBeSoldUpToItsStock() {
        Drink drink = new Drink("Corote", "100", 500, 150, Money.of("1.5"));

        assertTrue(drink.checkStock(150));
        assertFalse(drink.checkStock(151));
    }

    @Test
    void employeesGetConsecutiveIds() {
        Employee first =
                new Employee(
                        "Ada Crosby",
                        "Bodegueiro",
                        "none",
                        "none",
                        Money.of("101218.15"),
                        "14/08/1977");
        Employee second =
                new Employee(
                        "Alan Martin",
                        "Bodegueiro",
                        "none",
                        "none",
                        Money.of("230619.12"),
                        "25/12/1995");

        assertEquals(first.employeeId + 1, second.employeeId);
    }

    @Test
    void aCustomerShowsWhetherTheyBuyOnCredit() {
        Customer trusted = new Customer("Coltrane", "none", true, "none");
        Customer untrusted = new Customer("Charlie Sheen", "none", false, "none");

        assertTrue(trusted.toString().contains("|\n|   On credit: Yes|"));
        assertTrue(untrusted.toString().contains("|\n|   On credit: No|"));
    }
}
