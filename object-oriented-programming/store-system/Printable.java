import java.util.List;

/** Something the store can show as one row of a table: its kind, its name and a short summary. */
interface Printable {

    /** What it is, such as "Drink", "Customer" or "Company". */
    String kind();

    /** Its name. */
    String name();

    /** A few words on it, different for each kind. */
    String summary();

    /** A table with one row per item, whatever the class of each one. */
    static Table table(List<? extends Printable> items) {
        Table table = new Table(false, "Kind", "Name", "Summary");
        for (Printable item : items) {
            table.add(item.kind(), item.name(), item.summary());
        }
        return table;
    }
}
