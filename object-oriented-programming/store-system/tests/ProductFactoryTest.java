import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Scanner;

/** The factory of each kind of product, with values from a test, from the keyboard and a file. */
class ProductFactoryTest {
    @TempDir Path folder;

    /** Answers every question with a fixed value, and keeps the questions. */
    private static final class Answers implements ProductData {
        private final List<String> questions = new ArrayList<>();

        @Override
        public String text(String question) {
            questions.add(question);
            return "something";
        }

        @Override
        public double measure(String question, String name) {
            questions.add(question);
            return 600;
        }

        @Override
        public Money money(String question) {
            questions.add(question);
            return Money.of("0.5");
        }

        @Override
        public int stock() {
            questions.add("stock");
            return 20;
        }

        @Override
        public Money price() {
            questions.add("price");
            return Money.of("3.25");
        }
    }

    private static Product typed(ProductFactory factory, String name, String... lines) {
        byte[] input = (String.join("\n", lines) + "\n").getBytes(StandardCharsets.UTF_8);
        Scanner in = new Scanner(new ByteArrayInputStream(input), "UTF-8").useLocale(Locale.ROOT);
        return factory.create(name, new ProductQuestions(in));
    }

    private Product loaded(String record) throws IOException, StoreException {
        Path file = folder.resolve("store.txt");
        String text = "store-system 1\ncompany;Bodega;none;none\n" + record + "\nend;2\n";
        Files.write(file, text.getBytes(StandardCharsets.UTF_8));
        return StoreFile.load(file).catalog().products().get(0);
    }

    @Test
    void eachFactoryBuildsItsClassWithTheSharedValuesAndItsOwn() {
        Class<?>[] classes = {Drink.class, ReturnableDrink.class, Snack.class};
        ProductFactory[] factories = ProductFactory.values();
        assertEquals(classes.length, factories.length);
        for (int i = 0; i < factories.length; i++) {
            Product product = factories[i].create("Tubaína da Vovó", new Answers());

            assertSame(classes[i], product.getClass());
            assertEquals("Tubaína da Vovó", product.name());
            assertEquals(20, product.stock());
            assertEquals(Money.of("3.25"), product.unitPrice());
        }
    }

    @Test
    void aFactoryKnowsTheKindAndTheNumberOfValuesOfItsProducts() {
        for (ProductFactory factory : ProductFactory.values()) {
            Product product = factory.create("Tubaína da Vovó", new Answers());

            assertEquals(factory.kind(), product.kind());
            assertEquals(factory.ownValues(), product.ownValues().size(), factory.kind());
            assertSame(factory, ProductFactory.ofKind(product.kind()));
        }
    }

    @Test
    void theValuesAreAskedForInTheOrderOfTheConstructor() {
        Answers answers = new Answers();
        ProductFactory.RETURNABLE_DRINK.create("Litrão", answers);
        assertEquals(
                Arrays.asList(
                        "Alcohol content", "Quantity (In ml)", "stock", "price", "Bottle deposit"),
                answers.questions);

        answers = new Answers();
        ProductFactory.SNACK.create("Pastel de Vento", answers);
        assertEquals(Arrays.asList("Filling", "stock", "price"), answers.questions);
    }

    @Test
    void theSameProductComesOutOfTheMenuAndOutOfAFile() throws Exception {
        Product[][] pairs = {
            {
                typed(ProductFactory.DRINK, "Corote", "100", "500", "150", "1.5"),
                loaded("product;Drink;Corote;150;1.5;100;500.0")
            },
            {
                typed(ProductFactory.RETURNABLE_DRINK, "Litrão", "4.7", "1000", "48", "8.9", "1.5"),
                loaded("product;Returnable drink;Litrão;48;8.9;4.7;1000.0;1.5")
            },
            {
                typed(ProductFactory.SNACK, "Pastel de Vento", "air", "30", "2"),
                loaded("product;Snack;Pastel de Vento;30;2.0;air")
            },
        };
        for (Product[] pair : pairs) {
            assertSame(pair[0].getClass(), pair[1].getClass());
            assertEquals(pair[0].toString(), pair[1].toString());
            assertEquals(pair[0].ownValues(), pair[1].ownValues());
            assertEquals(pair[0].priceFor(3), pair[1].priceFor(3));
        }
    }

    @Test
    void aValueThatTheProductRefusesComesBackAsItsException() {
        assertThrows(
                InvalidNameException.class,
                () -> typed(ProductFactory.SNACK, "Empada de Nada", " ", "10", "4.5"));
        assertThrows(
                InvalidQuantityException.class,
                () -> typed(ProductFactory.DRINK, "Corote", "100", "-1", "150", "1.5"));
        assertThrows(
                InvalidNameException.class, () -> ProductFactory.SNACK.create(" ", new Answers()));
    }

    @Test
    void aKindThatDoesNotExistIsRefusedWithTheOnesThatDo() {
        InvalidValueException e =
                assertThrows(InvalidValueException.class, () -> ProductFactory.ofKind("Cheese"));

        assertEquals(
                "\"Cheese\" is not a kind of product. The kinds are Drink, Returnable drink and Snack.",
                e.getMessage());
    }

    @Test
    void aTextCanBeAskedForAfterANumber() {
        Scanner in = new Scanner("7\nsweet, they say\nand sour\n");
        ProductQuestions questions = new ProductQuestions(in);

        assertEquals(7, questions.stock());
        assertEquals("sweet, they say", questions.text("Taste"));
        assertEquals("and sour", questions.text("Aftertaste"));
    }
}
