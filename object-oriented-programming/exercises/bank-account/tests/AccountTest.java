import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

import org.junit.jupiter.api.Test;

class AccountTest {

    @Test
    void refusesToWithdrawMoreThanTheBalanceAndKeepsIt() {
        Account account = new Account();
        account.balance = 100;

        assertFalse(account.withdraw(1000));
        assertEquals(100, account.balance);
    }
}
