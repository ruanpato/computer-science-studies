import java.util.*;

class Date {
    private int dateMonth;
    private int dateDay;
    private int dateYear;

    private Date(int dateMonth, int dateDay, int dateYear) {
        this.dateDay = dateDay;
        this.dateMonth = dateMonth;
        this.dateYear = dateYear;
    }

    private void showDate() {
        System.out.printf("|   Expiry: %s:%s:%s|\n", this.day, this.month, this.year);
    }
}
