import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class StoreTest {

    @Test
    void aDrinkCanBeSoldUpToItsStock() {
        Drink drink = new Drink("Corote", "100", 500, 150, 1.5);

        assertTrue(drink.checkStock(150));
        assertFalse(drink.checkStock(151));
    }

    @Test
    void employeesGetConsecutiveIds() {
        Employee first =
                new Employee("Ada Crosby", "Bodegueiro", "none", "none", 101218.15, "14/08/1977");
        Employee second =
                new Employee("Alan Martin", "Bodegueiro", "none", "none", 230619.12, "25/12/1995");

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
