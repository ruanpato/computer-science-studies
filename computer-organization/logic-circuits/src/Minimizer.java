import java.util.ArrayList;
import java.util.List;
import java.util.SortedSet;
import java.util.TreeSet;

/**
 * The method of Quine and McCluskey: the prime implicants of a function, and the sums of them that
 * cover its ones with the fewest products and, among those, with the fewest literals.
 */
final class Minimizer {
    private final int inputs;
    private final Function function;
    private final List<Implicant> primes;
    private final List<List<Implicant>> best = new ArrayList<>();
    private int bestProducts = Integer.MAX_VALUE;
    private int bestLiterals = Integer.MAX_VALUE;

    private Minimizer(Function function, int inputs) {
        this.function = function;
        this.inputs = inputs;
        this.primes = primes(function, inputs);
    }

    /**
     * The products that take only allowed rows and that no other such product contains. Two
     * products that differ in one literal join into one without it; what never joins is prime.
     */
    static List<Implicant> primes(Function function, int inputs) {
        SortedSet<Implicant> primes = new TreeSet<>();
        SortedSet<Implicant> current = new TreeSet<>();
        function.allowed().forEach(row -> current.add(Implicant.minterm(row, inputs)));
        while (!current.isEmpty()) {
            SortedSet<Implicant> joined = new TreeSet<>();
            for (Implicant product : current) {
                boolean prime = true;
                for (int bit = 1; bit < 1 << inputs; bit <<= 1) {
                    if ((product.mask() & bit) != 0
                            && current.contains(
                                    new Implicant(product.mask(), product.value() ^ bit))) {
                        joined.add(new Implicant(product.mask() & ~bit, product.value() & ~bit));
                        prime = false;
                    }
                }
                if (prime) {
                    primes.add(product);
                }
            }
            current.clear();
            current.addAll(joined);
        }
        return List.copyOf(primes);
    }

    /** Every smallest sum of products of a function, each one sorted. */
    static List<List<Implicant>> minimal(Function function, int inputs) {
        Minimizer search = new Minimizer(function, inputs);
        search.cover(new ArrayList<>(), new TreeSet<>(function.ones()));
        return search.best.stream().distinct().toList();
    }

    /** Extends a partial sum by each prime that takes the hardest row still uncovered. */
    private void cover(List<Implicant> chosen, SortedSet<Integer> uncovered) {
        int literals = chosen.stream().mapToInt(Implicant::literals).sum();
        if (worse(chosen.size() + (uncovered.isEmpty() ? 0 : 1), literals)) {
            return;
        }
        if (uncovered.isEmpty()) {
            if (chosen.size() < bestProducts || literals < bestLiterals) {
                best.clear();
            }
            bestProducts = chosen.size();
            bestLiterals = literals;
            best.add(chosen.stream().sorted().toList());
            return;
        }
        List<Implicant> candidates = null;
        for (int row : uncovered) {
            List<Implicant> covering = primes.stream().filter(p -> p.covers(row)).toList();
            if (candidates == null || covering.size() < candidates.size()) {
                candidates = covering;
            }
        }
        for (Implicant prime : candidates) {
            SortedSet<Integer> rest = new TreeSet<>(uncovered);
            rest.removeIf(prime::covers);
            List<Implicant> longer = new ArrayList<>(chosen);
            longer.add(prime);
            cover(longer, rest);
        }
    }

    private boolean worse(int products, int literals) {
        return products > bestProducts || products == bestProducts && literals > bestLiterals;
    }
}
