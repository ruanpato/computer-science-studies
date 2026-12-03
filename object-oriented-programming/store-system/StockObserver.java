/** Someone who wants to know when the stock of a product changes. */
interface StockObserver {

    /**
     * Called once after each change, when the product already has its new stock. A sale or a
     * restock made from here is refused with an {@link IllegalStateException}.
     */
    void stockChanged(StockChange change);
}
