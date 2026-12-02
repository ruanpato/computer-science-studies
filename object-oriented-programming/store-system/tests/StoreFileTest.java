import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** A store saved to a file and loaded back, and the files that are refused. */
class StoreFileTest {
    private static final String[] FESTA = {
        "store-system 1",
        "company;Bodega do Joãozin;none;none",
        "product;Drink;Corote;140;1.5;100;500.0",
        "product;Returnable drink;Litrão Estupidamente Gelado;46;8.9;4.7;1000.0;1.5",
        "product;Snack;Pastel de Vento;27;2.0;air",
        "customer;Coltrane;none;yes;none",
        "customer;Charlie Sheen;none;no;none",
        "employee;7;Ada Crosby;Bodegueiro;none;none;101218.15;14/08/1977",
        "sale;2026-05-01T18:30:15;Snack;Pastel de Vento;3;3 for the price of 2;4.0",
        "end;8",
    };

    @TempDir Path folder;

    private Path write(String... lines) throws IOException {
        Path file = folder.resolve("store.txt");
        String text = String.join("\n", lines) + "\n";
        return Files.write(file, text.getBytes(StandardCharsets.UTF_8));
    }

    /** Everything the store holds, as text. */
    private static String describe(Store store) {
        StringBuilder text = new StringBuilder(store.company().toString());
        text.append(store.company().companyPhone);
        store.catalog().products().forEach(text::append);
        store.customers().forEach(text::append);
        store.employees().forEach(text::append);
        for (Sale sale : store.sales()) {
            text.append(sale.when()).append('|').append(sale.kind()).append('|');
            text.append(sale.product()).append('|').append(sale.quantity()).append('|');
            text.append(sale.rule()).append('|').append(sale.total()).append('\n');
        }
        return text.toString();
    }

    private StoreFileException refused(String... lines) throws IOException {
        Path file = write(lines);
        return assertThrows(StoreFileException.class, () -> StoreFile.load(file));
    }

    /** The lines of a good file with one of them, counted from 1, changed. */
    private static String[] with(int number, String line) {
        String[] lines = FESTA.clone();
        lines[number - 1] = line;
        return lines;
    }

    @Test
    void aFileWrittenByHandIsLoadedIntoObjectsAndSavedAsTheSameBytes() throws Exception {
        Path file = write(FESTA);

        Store store = StoreFile.load(file);
        Path saved = folder.resolve("saved.txt");
        StoreFile.save(saved, store);

        Product litrao = store.catalog().find("Litrão Estupidamente Gelado");
        assertSame(ReturnableDrink.class, litrao.getClass());
        assertEquals(Money.of("20.8"), litrao.priceFor(2));
        assertEquals(46, litrao.stock());
        assertTrue(store.customers().get(0).customerReliability);
        assertFalse(store.customers().get(1).customerReliability);
        assertEquals(7, store.employees().get(0).employeeId);
        assertEquals(LocalDateTime.of(2026, 5, 1, 18, 30, 15), store.sales().get(0).when());
        assertEquals(Money.of("4"), store.sales().get(0).total());
        assertArrayEquals(Files.readAllBytes(file), Files.readAllBytes(saved));
    }

    @Test
    void theSampleStoreWithSalesIsReadBackIdentical() throws Exception {
        Store store = SampleStore.create();
        store.sell("Pastel de Vento", 7);
        store.sell("Mixtus Artis Cabernet Sauvignon Merlot 2017", 2);
        Path file = folder.resolve("store.txt");

        StoreFile.save(file, store);

        assertEquals(describe(store), describe(StoreFile.load(file)));
    }

    @Test
    void anyTextInAnyFieldIsReadBackIdentical() throws Exception {
        String[] pieces = {";", "\\", "\n", "\r", "n", "\"", " ", "ã", "e\u0301", "🍺", "\t", "#"};
        Random random = new Random(80);
        for (int round = 0; round < 200; round++) {
            List<String> texts = new ArrayList<>();
            for (int i = 0; i < 12; i++) {
                StringBuilder text = new StringBuilder("x");
                for (int j = random.nextInt(8); j > 0; j--) {
                    text.append(pieces[random.nextInt(pieces.length)]);
                }
                texts.add(text.toString());
            }
            Store store = new Store(new Company(texts.get(0), texts.get(1), texts.get(2)));
            store.catalog().add(new Snack(texts.get(3), texts.get(4), 10, Money.of("0.05")));
            store.catalog()
                    .add(
                            new Drink(
                                    "y" + texts.get(5),
                                    texts.get(6),
                                    random.nextDouble() + 1e-9,
                                    random.nextInt(Integer.MAX_VALUE),
                                    Money.of("999999999999.99")));
            store.customers().add(new Customer(texts.get(7), texts.get(8), true, ""));
            store.employees()
                    .add(
                            new Employee(
                                    texts.get(9),
                                    texts.get(10),
                                    "",
                                    "",
                                    Money.ZERO,
                                    texts.get(11)));
            store.sell(texts.get(3), 1 + random.nextInt(10));
            Path file = folder.resolve("store.txt");

            StoreFile.save(file, store);

            assertEquals(describe(store), describe(StoreFile.load(file)));
        }
    }

    @Test
    void theLargestSalePossibleIsReadBackIdentical() throws Exception {
        Store store = new Store(new Company("Bodega do Joãozin", "none", "none"));
        Money price = Money.of("999999999999.99");
        store.catalog().add(new ReturnableDrink("Ouro", "0", 1, Integer.MAX_VALUE, price, price));
        store.sell("Ouro", Integer.MAX_VALUE);
        Path file = folder.resolve("store.txt");

        StoreFile.save(file, store);

        assertEquals(describe(store), describe(StoreFile.load(file)));
    }

    @Test
    void theNextEmployeeHiredGetsAnIdAfterTheLoadedOnes() throws Exception {
        int id = Employee.employeeIdSequence + 41;
        StoreFile.load(
                write(with(8, "employee;" + id + ";Ada Crosby;Bodegueiro;none;none;1.0;none")));

        Employee next = new Employee("Bia", "Caixa", "none", "none", Money.of("1"), "none");

        assertEquals(id + 1, next.employeeId);
    }

    @Test
    void aFileWithWindowsLineEndsAndAByteOrderMarkIsLoaded() throws Exception {
        Path file = folder.resolve("store.txt");
        String text = "\uFEFF" + String.join("\r\n", FESTA) + "\r\n";
        Files.write(file, text.getBytes(StandardCharsets.UTF_8));

        assertEquals(describe(StoreFile.load(write(FESTA))), describe(loadText(text)));
    }

    private Store loadText(String text) throws Exception {
        Path file = folder.resolve("other.txt");
        return StoreFile.load(Files.write(file, text.getBytes(StandardCharsets.UTF_8)));
    }

    @Test
    void aFileCutShortAnywhereIsRefused() throws Exception {
        Path file = write(FESTA);
        byte[] whole = Files.readAllBytes(file);
        // Without its last byte, the end of the last line, the file still has every record.
        for (int length = 0; length < whole.length - 1; length++) {
            Files.write(file, Arrays.copyOf(whole, length));
            try {
                StoreFile.load(file);
            } catch (StoreFileException | CharacterCodingException e) {
                continue;
            }
            throw new AssertionError("loaded a file cut to " + length + " bytes");
        }
    }

    @Test
    void aBadLineIsReportedWithItsNumber() throws Exception {
        Object[][] cases = {
            {2, "company;Bodega", "This record has 2 fields, and it needs 4."},
            {2, "customer;Coltrane;none;yes;none", "The second line, and no other, is the company"},
            {3, "company;Outra;none;none", "The second line, and no other, is the company"},
            {3, "product;Drink;Corote;many;1.5;100;500.0", "The stock must be a whole number"},
            {3, "product;Drink;Corote;-1;1.5;100;500.0", "The stock must be 0 or more, not -1."},
            {3, "product;Drink;Corote;1;1,5;100;500.0", "a number with at most two decimals"},
            {3, "product;Drink;Corote;1;1.5;100;NaN", "The volume must be a number greater"},
            {3, "product;Drink;Corote;1;1.5;100;full", "The volume must be a number, not"},
            {3, "product;Drink; ;1;1.5;100;500.0", "The name of a product cannot be blank."},
            {3, "product;Drink;Corote;1;1.5;100;500.0;1", "has 8 fields, and it needs 7"},
            {3, "product;Cheese;Canastra;1;1.5", "\"Cheese\" is not a kind of product."},
            {3, "product;Snack", "This record has 2 fields, and it needs 5."},
            {5, "product;Snack;Corote;27;2.0;air", "A product named Corote is already registered"},
            {6, "customer;Coltrane;none;maybe;none", "Buying on credit must be yes or no"},
            {7, "supplier;Zé;none", "\"supplier\" is not a kind of record."},
            {7, "", "\"\" is not a kind of record."},
            {7, "customer;C:\\Sheen;none;no;none", "A backslash goes before"},
            {7, "customer;Sheen;none;no;none\\", "A backslash goes before"},
            {8, "employee;7;Ada;Bodegueiro;none;none;-1;none", "The salary must be a number of 0"},
            {8, "employee;-7;Ada;Bodegueiro;none;none;1;none", "The id of an employee must be 0"},
            {9, "sale;yesterday;Snack;Pastel;3;rule;4.0", "The date of a sale is written like"},
            {9, "sale;2026-02-30T10:00:00;Snack;Pastel;3;rule;4.0", "The date of a sale"},
            {9, "sale;2026-05-01T18:30:15;Snack;Pastel;0;rule;4.0", "The quantity sold must be 1"},
            {10, "end;7", "The end record counts 7 records, and there are 8."},
            {10, "end;all", "The number of records must be a whole number"},
        };
        for (Object[] bad : cases) {
            int number = (Integer) bad[0];
            StoreFileException e = refused(with(number, (String) bad[1]));
            assertEquals(number, e.line(), e.getMessage());
            assertTrue(
                    e.getMessage().startsWith("Line " + number + ": ")
                            && e.getMessage().contains((String) bad[2]),
                    e.getMessage());
        }
    }

    @Test
    void twoEmployeesCannotShareAnId() throws Exception {
        StoreFileException e =
                refused(with(9, "employee;7;Alan Martin;Bodegueiro;none;none;1.0;none"));

        assertEquals("Line 9: Another employee has the id 7.", e.getMessage());
    }

    @Test
    void anotherFormatOrAnotherVersionIsRefusedAtTheFirstLine() throws Exception {
        assertEquals(
                "Line 1: The file is in version 2 of the format, and this program reads version 1.",
                refused(with(1, "store-system 2")).getMessage());
        assertEquals(
                "Line 1: A store file starts with \"store-system 1\".",
                refused("|   Price of 3 of each product|").getMessage());
    }

    @Test
    void nothingCanComeAfterTheEndAndACompanyIsNeeded() throws Exception {
        List<String> longer = new ArrayList<>(Arrays.asList(FESTA));
        longer.add("customer;Late;none;no;none");

        assertEquals(10, refused(longer.toArray(new String[0])).line());
        assertEquals(
                "Line 2: The file has no company.",
                refused("store-system 1", "end;0").getMessage());
    }

    @Test
    void aMissingFileAndAFileInAnotherEncodingAreErrorsOfReading() throws Exception {
        Path latin = folder.resolve("latin.txt");
        Files.write(latin, String.join("\n", FESTA).getBytes(StandardCharsets.ISO_8859_1));

        assertThrows(
                NoSuchFileException.class, () -> StoreFile.load(folder.resolve("missing.txt")));
        assertThrows(CharacterCodingException.class, () -> StoreFile.load(latin));
    }
}
