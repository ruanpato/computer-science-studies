import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;

class UserTest {

    private static String printedBy(Runnable action) {
        PrintStream standardOutput = System.out;
        ByteArrayOutputStream printed = new ByteArrayOutputStream();
        System.setOut(new PrintStream(printed, true, StandardCharsets.UTF_8));
        try {
            action.run();
        } finally {
            System.setOut(standardOutput);
        }
        return printed.toString(StandardCharsets.UTF_8);
    }

    @Test
    void aUserPrintsAsAPersonFollowedByTheEmail() {
        Person person = new Person("Priscila", 15);
        User user = new User("Pedro", 18, 12345, "pedro");

        assertEquals("Age: 15 Name: Priscila", person.toString());
        assertEquals("Age: 18 Name: Pedro Email: pedro", user.toString());
    }

    @Test
    void comparingAgesNamesTheOlderPerson() {
        Person person = new Person("Priscila", 15);
        User user = new User("Pedro", 18, 12345, "pedro");

        assertEquals("Pedro is older!\n", printedBy(() -> user.compareAgeWith(person)));
        assertEquals("Pedro is older!\n", printedBy(() -> person.compareAgeWith(user)));
    }

    @Test
    void accessNeedsTheEmailAndThePassword() {
        User user = new User("Pedro", 18, 12345, "pedro");

        assertTrue(user.access("pedro", 12345));
        assertFalse(user.access("pedro", 54321));
        assertFalse(user.access("priscila", 12345));
        assertEquals("Wrong email!\n", printedBy(() -> user.access("priscila", 12345)));
    }
}
