import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

import java.util.Scanner;

class StoreTest {
    @Test
    void addingACustomerLeavesTheOtherCustomersAsTheyWere() {
        Store store = new Store(new Company("Bodega do Joãozin", "none", "none"));
        store.customers().add(new Customer("Coltrane", "none", true, "+1-001-709-1967"));
        Scanner in = new Scanner("1\nMaria\nnone\n+1-555-012-3456\n1\n0\n");

        new CustomersMenu(store, in).show();

        Customer coltrane = store.customers().get(0);
        Customer maria = store.customers().get(1);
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
