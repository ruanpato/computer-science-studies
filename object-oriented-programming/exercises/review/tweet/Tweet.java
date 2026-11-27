public class Tweet {
    private String author;
    private String message;
    protected int date;
    public String hash;

    public void retweet() {
        System.out.println(
                "Author: "
                        + this.author
                        + "\nMessage: RT "
                        + this.message
                        + "\nDate: "
                        + this.date
                        + "\nHash: "
                        + this.hash);
    }

    // Getters
    public String getAuthor() {
        return author;
    }

    public String getMessage() {
        return message;
    }

    public int getDate() {
        return date;
    }

    public String getHash() {
        return hash;
    }

    // Setters
    public void setAuthor(String auxAuthor) {
        this.author = auxAuthor;
    }

    public void setMessage(String auxMessage) {
        this.message = auxMessage;
    }

    public void setDate(int auxDate) {
        this.date = auxDate;
    }

    public void setHash(String auxHash) {
        this.hash = auxHash;
    }
}
