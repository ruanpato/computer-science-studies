import java.io.IOException;
import java.nio.charset.CharacterCodingException;
import java.nio.file.NoSuchFileException;
import java.util.List;
import java.util.Scanner;

/** The menu of the files: save the store, load one that was saved, and export the sales. */
class FilesMenu {
    private Store store;
    private final Scanner in;

    public FilesMenu(Store store, Scanner in) {
        this.store = store;
        this.in = in;
    }

    /** Shows the menu and returns the store to go on with: the same one, or the last one loaded. */
    public Store show() {
        int option;
        do {
            System.out.print(
                    "\n\n"
                            + Line.title("Files menu")
                            + "\n|   1) Save the store to a file.|\n|   2) Load a store from a file.|\n|   3) Export the sales to a CSV file.|\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
            option = Input.nextInt(in);
            switch (option) {
                case 1:
                    save();
                    break;
                case 2:
                    load();
                    break;
                case 3:
                    exportSales();
                    break;
                case 0:
                    break;
                case 1938:
                    MainMenu.exit();
                    break;
                default:
                    System.out.println("\n\n" + Line.problem("Invalid option") + "\n\n");
            }
        } while (option != 0);
        return store;
    }

    private void save() {
        System.out.print("\n\n");
        FileQuestion.write(
                in, "Store with " + contents(store), file -> StoreFile.save(file, store));
    }

    private void exportSales() {
        System.out.print("\n\n");
        FileQuestion.write(
                in,
                "Table with " + count(store.sales(), "sale"),
                file -> SalesCsv.save(file, store.sales()));
    }

    /** Puts the store of the file named in the place of the open one, which a bad file leaves. */
    private void load() {
        System.out.print("\n\n");
        String name = FileQuestion.name(in);
        try {
            store = StoreFile.load(FileQuestion.path(name));
            System.out.print(
                    Line.done("Store with " + contents(store) + " loaded from " + name + ".")
                            + "\n\n\n");
        } catch (InvalidValueException e) {
            refuse(e.getMessage());
        } catch (StoreFileException e) {
            refuse(name + " is not a store that can be loaded. " + e.getMessage());
        } catch (NoSuchFileException e) {
            refuse("There is no file " + name + ". Option 1 saves the store to a new file.");
        } catch (CharacterCodingException e) {
            refuse(name + " is not a text file in UTF-8.");
        } catch (IOException e) {
            refuse("Could not read " + name + " (" + e.getClass().getSimpleName() + ").");
        }
    }

    private static void refuse(String problem) {
        System.out.print(Line.problem(problem) + "\n|   The open store stays as it was.|\n\n\n");
    }

    private static String contents(Store store) {
        return count(store.catalog().products(), "product")
                + ", "
                + count(store.customers(), "customer")
                + ", "
                + count(store.employees(), "employee")
                + " and "
                + count(store.sales(), "sale");
    }

    private static String count(List<?> items, String name) {
        return items.size() + " " + name + (items.size() == 1 ? "" : "s");
    }
}
