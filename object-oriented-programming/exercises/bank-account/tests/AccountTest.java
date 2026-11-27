import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class AccountTest {

    @Test
    void withdrawingWithinTheBalanceTakesTheAmountOut() {
        Account account = new Account();
        account.balance = 100;

        assertTrue(account.withdraw(30));
        assertEquals(70, account.balance);
    }

    @Test
    void refusesToWithdrawMoreThanTheBalanceAndKeepsIt() {
        Account account = new Account();
        account.balance = 100;

        assertFalse(account.withdraw(1000));
        assertEquals(100, account.balance);
    }
}
