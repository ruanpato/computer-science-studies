/**
 * Where the values of a new product come from. A {@link ProductFactory} asks for them one by one,
 * without knowing whether someone types them or a file has them.
 */
interface ProductData {

    /** A text, such as a filling. */
    String text(String question);

    /**
     * A measure.
     *
     * @param question what to ask, such as "Quantity (In ml)"
     * @param name what it is, such as "volume", for the message when it is not a number
     */
    double measure(String question, String name);

    /** An amount of money other than the price, such as a deposit. */
    Money money(String question);

    int stock();

    Money price();
}
