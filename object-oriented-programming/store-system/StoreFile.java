import java.io.IOException;
import java.nio.file.Path;
import java.time.DateTimeException;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Set;

/**
 * Saves a store to a text file and loads it back. The README describes the format: a first line
 * with its name and version, one line per record, and a last line that counts the records, so that
 * a file cut short is noticed.
 */
final class StoreFile {
    private static final String FORMAT = "store-system";
    private static final String VERSION = "1";

    /** The fields that the record of every product has: "product", kind, name, stock and price. */
    private static final int PRODUCT_FIELDS = 5;

    private StoreFile() {}

    /**
     * Saves the whole store to {@code file}, replacing what it held.
     *
     * @throws IOException if the file cannot be written; then it is as it was
     */
    static void save(Path file, Store store) throws IOException {
        TextFile.replace(file, lines(store));
    }

    /**
     * The store saved in {@code file}.
     *
     * @throws StoreFileException if a line of the file is not what the format asks for
     * @throws IOException if the file cannot be read
     */
    static Store load(Path file) throws IOException, StoreFileException {
        return store(TextFile.read(file));
    }

    private static List<String> lines(Store store) {
        List<String> lines = new ArrayList<>();
        lines.add(FORMAT + " " + VERSION);
        Company company = store.company();
        lines.add(
                line(
                        "company",
                        company.companyTradeName,
                        company.companyCnpj,
                        company.companyPhone));
        for (Product product : store.catalog().products()) {
            List<String> fields =
                    new ArrayList<>(
                            Arrays.asList(
                                    "product",
                                    product.kind(),
                                    product.name(),
                                    String.valueOf(product.stock()),
                                    product.unitPrice().decimal()));
            fields.addAll(product.ownValues());
            lines.add(Fields.join(fields));
        }
        for (Customer customer : store.customers()) {
            lines.add(
                    line(
                            "customer",
                            customer.customerName,
                            customer.customerCpf,
                            customer.customerReliability ? "yes" : "no",
                            customer.customerPhone));
        }
        for (Employee employee : store.employees()) {
            lines.add(
                    line(
                            "employee",
                            String.valueOf(employee.employeeId),
                            employee.employeeName,
                            employee.employeeRole,
                            employee.employeePhone,
                            employee.employeeCpf,
                            employee.employeeSalary.decimal(),
                            employee.hiringDate));
        }
        for (Sale sale : store.sales()) {
            lines.add(
                    line(
                            "sale",
                            DateTimeFormatter.ISO_LOCAL_DATE_TIME.format(sale.when()),
                            sale.kind(),
                            sale.product(),
                            String.valueOf(sale.quantity()),
                            sale.rule(),
                            sale.total().decimal()));
        }
        lines.add(line("end", String.valueOf(lines.size() - 1)));
        return lines;
    }

    private static String line(String... fields) {
        return Fields.join(Arrays.asList(fields));
    }

    private static Store store(List<String> lines) throws StoreFileException {
        checkHeader(lines.isEmpty() ? "" : lines.get(0));
        Store store = null;
        Set<Integer> employeeIds = new HashSet<>();
        for (int i = 1; i < lines.size(); i++) {
            int number = i + 1;
            try {
                List<String> fields = Fields.split(lines.get(i));
                String record = fields.get(0);
                if (record.equals("end")) {
                    checkEnd(fields, i - 1, number, lines.size());
                    if (store == null) {
                        throw new InvalidValueException("The file has no company.");
                    }
                    return store;
                }
                if (record.equals("company") != (store == null)) {
                    throw new InvalidValueException(
                            "The second line, and no other, is the company.");
                }
                switch (record) {
                    case "company":
                        need(fields, 4);
                        store = new Store(new Company(fields.get(1), fields.get(2), fields.get(3)));
                        break;
                    case "product":
                        store.catalog().add(product(fields));
                        break;
                    case "customer":
                        store.customers().add(customer(fields));
                        break;
                    case "employee":
                        need(fields, 8);
                        if (!employeeIds.add(wholeNumber("id", fields.get(1)))) {
                            throw new InvalidValueException(
                                    "Another employee has the id " + fields.get(1) + ".");
                        }
                        store.employees().add(employee(fields));
                        break;
                    case "sale":
                        store.addPastSale(sale(fields));
                        break;
                    default:
                        throw new InvalidValueException(
                                "\""
                                        + record
                                        + "\" is not a kind of record. The kinds are company, product, customer, employee, sale and end.");
                }
            } catch (InvalidValueException | DuplicateProductException e) {
                throw new StoreFileException(number, e.getMessage());
            }
        }
        throw new StoreFileException(
                lines.size(),
                "The file stops here, without its end record. It may be a copy that was cut short.");
    }

    private static void checkHeader(String header) throws StoreFileException {
        if (!header.startsWith(FORMAT + " ")) {
            throw new StoreFileException(
                    1, "A store file starts with \"" + FORMAT + " " + VERSION + "\".");
        }
        String version = header.substring(FORMAT.length() + 1);
        if (!version.equals(VERSION)) {
            throw new StoreFileException(
                    1,
                    "The file is in version "
                            + version
                            + " of the format, and this program reads version "
                            + VERSION
                            + ".");
        }
    }

    private static void checkEnd(List<String> fields, int records, int number, int lines) {
        need(fields, 2);
        int counted = wholeNumber("number of records", fields.get(1));
        if (counted != records) {
            throw new InvalidValueException(
                    "The end record counts "
                            + counted
                            + " records, and there are "
                            + records
                            + ".");
        }
        if (number != lines) {
            throw new InvalidValueException("Nothing can come after the end record.");
        }
    }

    /** Builds a product from a record: the kind named there picks the factory. */
    private static Product product(List<String> fields) {
        if (fields.size() < PRODUCT_FIELDS) {
            need(fields, PRODUCT_FIELDS);
        }
        ProductData data = new ProductFields(fields);
        ProductFactory factory = ProductFactory.ofKind(fields.get(1));
        need(fields, PRODUCT_FIELDS + factory.ownValues());
        return factory.create(fields.get(2), data);
    }

    /** The values of a product as its record has them: the ones of its kind are at the end. */
    private static final class ProductFields implements ProductData {
        private final int stock;
        private final Money price;
        private final Iterator<String> ownValues;

        ProductFields(List<String> fields) {
            stock = wholeNumber("stock", fields.get(3));
            price = Money.of(fields.get(4));
            ownValues = fields.subList(PRODUCT_FIELDS, fields.size()).iterator();
        }

        @Override
        public String text(String question) {
            return ownValues.next();
        }

        @Override
        public double measure(String question, String name) {
            return number(name, ownValues.next());
        }

        @Override
        public Money money(String question) {
            return Money.of(ownValues.next());
        }

        @Override
        public int stock() {
            return stock;
        }

        @Override
        public Money price() {
            return price;
        }
    }

    private static Customer customer(List<String> fields) {
        need(fields, 5);
        String credit = fields.get(3);
        if (!credit.equals("yes") && !credit.equals("no")) {
            throw new InvalidValueException(
                    "Buying on credit must be yes or no, not \"" + credit + "\".");
        }
        return new Customer(fields.get(1), fields.get(2), credit.equals("yes"), fields.get(4));
    }

    private static Employee employee(List<String> fields) {
        return new Employee(
                wholeNumber("id", fields.get(1)),
                fields.get(2),
                fields.get(3),
                fields.get(4),
                fields.get(5),
                Money.of(fields.get(6)),
                fields.get(7));
    }

    private static Sale sale(List<String> fields) {
        need(fields, 7);
        return new Sale(
                moment(fields.get(1)),
                fields.get(2),
                fields.get(3),
                wholeNumber("quantity sold", fields.get(4)),
                fields.get(5),
                Money.of(fields.get(6)));
    }

    private static void need(List<String> fields, int count) {
        if (fields.size() != count) {
            throw new InvalidValueException(
                    "This record has "
                            + fields.size()
                            + " fields, and it needs "
                            + count
                            + ". A semicolon inside a field is written \\;.");
        }
    }

    private static int wholeNumber(String what, String text) {
        try {
            return Integer.parseInt(text);
        } catch (NumberFormatException e) {
            throw new InvalidValueException(
                    "The " + what + " must be a whole number, not \"" + text + "\".");
        }
    }

    private static double number(String what, String text) {
        try {
            return Double.parseDouble(text);
        } catch (NumberFormatException e) {
            throw new InvalidValueException(
                    "The " + what + " must be a number, not \"" + text + "\".");
        }
    }

    private static LocalDateTime moment(String text) {
        try {
            return LocalDateTime.parse(text);
        } catch (DateTimeException e) {
            throw new InvalidValueException(
                    "The date of a sale is written like 2026-05-01T18:30:00, not \""
                            + text
                            + "\".");
        }
    }
}
