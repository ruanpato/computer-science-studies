import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;
import java.util.TreeSet;

/** The simplified sums against a search that knows nothing about prime implicants. */
class MinimizerTest {
    private static final int PRODUCT = 1000;

    /** The cost that the minimizer brings down: products first, and then literals. */
    private static int cost(List<Implicant> sum) {
        return sum.size() * PRODUCT + sum.stream().mapToInt(Implicant::literals).sum();
    }

    /**
     * The smallest cost of any sum of products of a function. It takes every product that stays in
     * the allowed rows, prime or not, and finds the cheapest way to reach each set of covered ones,
     * from the empty set up.
     */
    private static int smallestCost(Function function, int inputs) {
        List<Integer> ones = List.copyOf(function.ones());
        List<int[]> products = new ArrayList<>();
        for (int mask = 0; mask < 1 << inputs; mask++) {
            for (int value = 0; value < 1 << inputs; value++) {
                if ((value & ~mask) == 0) {
                    int covered = 0;
                    boolean allowed = true;
                    for (int row = 0; row < 1 << inputs; row++) {
                        if ((row & mask) == value) {
                            allowed &= function.asked(row) != '0';
                            covered |= function.asked(row) == '1' ? 1 << ones.indexOf(row) : 0;
                        }
                    }
                    if (allowed && covered != 0) {
                        products.add(new int[] {covered, PRODUCT + Integer.bitCount(mask)});
                    }
                }
            }
        }
        int[] best = new int[1 << ones.size()];
        Arrays.fill(best, Integer.MAX_VALUE);
        best[0] = 0;
        for (int set = 0; set < best.length; set++) {
            if (best[set] < Integer.MAX_VALUE) {
                for (int[] product : products) {
                    int larger = set | product[0];
                    best[larger] = Math.min(best[larger], best[set] + product[1]);
                }
            }
        }
        return best[best.length - 1];
    }

    private static void check(Function function, int inputs) {
        List<List<Implicant>> sums = Minimizer.minimal(function, inputs);
        assertTrue(!sums.isEmpty(), () -> "no sum for " + function);
        int smallest = smallestCost(function, inputs);
        for (List<Implicant> sum : sums) {
            assertEquals(smallest, cost(sum), () -> "cost of " + sum + " for " + function);
            for (int row = 0; row < 1 << inputs; row++) {
                int line = row;
                char given = sum.stream().anyMatch(product -> product.covers(line)) ? '1' : '0';
                char asked = function.asked(row);
                assertTrue(asked == 'x' || asked == given, () -> "row " + line + " of " + function);
            }
        }
        assertEquals(sums.size(), sums.stream().distinct().count());
    }

    private static Function random(Random random, int inputs, int weightOfOnes) {
        Function function = new Function("f", new TreeSet<>(), new TreeSet<>());
        for (int row = 0; row < 1 << inputs; row++) {
            int choice = random.nextInt(10);
            if (choice < weightOfOnes) {
                function.ones().add(row);
            } else if (choice == 9) {
                function.dontCares().add(row);
            }
        }
        return function;
    }

    @Test
    @DisplayName("No sum of products of the three circuits is smaller than the simplified one")
    void outputsOfTheCircuits() {
        for (Circuit circuit : Circuit.ALL) {
            circuit.outputs().forEach(output -> check(output, circuit.inputs().size()));
        }
    }

    @Test
    @DisplayName(
            "The 6561 tables of three inputs with 0, 1 and x are all simplified as far as they go")
    void everyTableOfThreeInputs() {
        for (int table = 0; table < 6561; table++) {
            Function function = new Function("f" + table, new TreeSet<>(), new TreeSet<>());
            int digits = table;
            for (int row = 0; row < 8; row++, digits /= 3) {
                if (digits % 3 == 1) {
                    function.ones().add(row);
                } else if (digits % 3 == 2) {
                    function.dontCares().add(row);
                }
            }
            check(function, 3);
        }
    }

    @Test
    @DisplayName("300 random tables of four inputs and 60 of five agree with the search")
    void randomTables() {
        Random random = new Random(136);
        for (int i = 0; i < 300; i++) {
            check(random(random, 4, 2 + i % 5), 4);
        }
        for (int i = 0; i < 60; i++) {
            check(random(random, 5, 2 + i % 2), 5);
        }
    }

    @Test
    @DisplayName("The primes of the majority are its three pairs of inputs")
    void primesOfTheMajority() {
        Circuit majority = Circuit.named("majority");
        assertEquals(
                List.of(new Implicant(6, 6), new Implicant(5, 5), new Implicant(3, 3)),
                Minimizer.primes(majority.output("m"), 3));
    }

    @Test
    @DisplayName(
            "Segment g has two smallest sums, and the circuit takes the one that shares a gate")
    void tieDecidedBySharing() {
        Circuit display = Circuit.named("seven-segment");
        assertEquals(2, Minimizer.minimal(display.output("g"), 4).size());
        Design design = Design.simplified(display);
        assertTrue(design.text(design.sum("f")).contains("d2 d0'"));
        assertTrue(design.text(design.sum("g")).contains("d2 d0'"));
    }
}
