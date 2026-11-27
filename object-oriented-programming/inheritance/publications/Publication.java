import java.text.*;
import java.util.*;

class Publication {
    private String name;
    private double issuePrice;
    protected double annualFee;
    private int publisherCode;

    Scanner in = new Scanner(System.in);

    public Publication(String name, double issuePrice, int publisherCode) {
        setName(name);
        setIssuePrice(issuePrice);
        setPublisherCode(publisherCode);
    }

    public void calculateAnnualFee() {
        setAnnualFee((getIssuePrice() * 12));
    }

    public void printData() {
        DecimalFormat df = new DecimalFormat("0.##");
        String dx;
        dx = df.format(getIssuePrice());
        System.out.print(
                "|   Publisher code: "
                        + getPublisherCode()
                        + "|\n|   Name: "
                        + getName()
                        + "|\n|   Issue price: R$ "
                        + dx);
        dx = df.format(getAnnualFee());
        System.out.print("|\n|   Annual fee: R$ " + dx + "|\n");
    }

    public void setName(String name) {
        this.name = name;
    }

    public void setIssuePrice(double issuePrice) {
        this.issuePrice = issuePrice;
    }

    public void setAnnualFee(double annualFee) {
        this.annualFee = annualFee;
    }

    public void setPublisherCode(int publisherCode) {
        this.publisherCode = publisherCode;
    }

    public String getName() {
        return this.name;
    }

    public double getIssuePrice() {
        return this.issuePrice;
    }

    public double getAnnualFee() {
        return this.annualFee;
    }

    public int getPublisherCode() {
        return this.publisherCode;
    }
}
