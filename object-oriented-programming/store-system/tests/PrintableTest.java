import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.List;

/** Products, people and the company listed through the Printable interface. */
class PrintableTest {
    private final List<Printable> everything =
            Arrays.asList(
                    new Drink("Corote", "100", 500, 150, Money.of("1.5")),
                    new ReturnableDrink(
                            "Litrão Estupidamente Gelado",
                            "4.7",
                            1000,
                            48,
                            Money.of("8.9"),
                            Money.of("1.5")),
                    new Snack("Ovo Colorido", "a mystery", 24, Money.of("1.25")),
                    new Customer("Coltrane", "none", true, "none"),
                    new Customer("Charlie Sheen", "none", false, "none"),
                    new Employee(
                            "Ada Crosby",
                            "Bodegueiro",
                            "none",
                            "none",
                            Money.of("101218.15"),
                            "none"),
                    new Company("Bodega do Joãozin", "none", "none"));

    @Test
    void eachClassAnswersTheSameThreeQuestionsInItsOwnWay() {
        String[][] expected = {
            {"Drink", "Corote", "100% alcohol, 500.0 ml, 150 in stock"},
            {
                "Returnable drink",
                "Litrão Estupidamente Gelado",
                "4.7% alcohol, 1000.0 ml, 48 in stock, deposit 1.5"
            },
            {"Snack", "Ovo Colorido", "filled with a mystery, 24 in stock"},
            {"Customer", "Coltrane", "buys on credit"},
            {"Customer", "Charlie Sheen", "pays up front"},
            {"Employee", "Ada Crosby", null},
            {"Company", "Bodega do Joãozin", "runs the store"},
        };
        for (int i = 0; i < everything.size(); i++) {
            Printable item = everything.get(i);
            assertEquals(expected[i][0], item.kind());
            assertEquals(expected[i][1], item.name());
            if (expected[i][2] != null) {
                assertEquals(expected[i][2], item.summary());
            }
        }
    }

    @Test
    void anEmployeeSummaryGivesTheRoleAndTheId() {
        Employee keeper =
                new Employee(
                        "Alan Martin", "Bodegueiro", "none", "none", Money.of("230619.12"), "none");

        assertEquals("Bodegueiro, id " + keeper.employeeId, keeper.summary());
    }

    @Test
    void theTableHasAHeaderAndOneRowOfEqualWidthPerItem() {
        String[] lines = Printable.table(everything).toString().split("\n");

        assertEquals(everything.size() + 1, lines.length);
        for (String line : lines) {
            assertEquals(lines[0].length(), line.length(), line);
        }
        assertEquals(
                "|   Company           Bodega do Joãozin            runs the store"
                        + "                                   |",
                lines[lines.length - 1]);
    }

    @Test
    void aRowNeedsOneCellPerColumn() {
        Table table = new Table(false, "Kind", "Name");

        assertThrows(IllegalArgumentException.class, () -> table.add("only one"));
    }
}
