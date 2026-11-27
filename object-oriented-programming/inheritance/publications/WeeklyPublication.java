import java.text.*;

class WeeklyPublication extends Publication {
    private double deliveryFee;

    public WeeklyPublication(String name, double issuePrice, int publisherCode) {
        super(name, issuePrice, publisherCode);
        setDeliveryFee(issuePrice);
    }

    public void calculateDeliveryFees() {
        setDeliveryFee((getIssuePrice() * 0.05));
    }

    @Override
    public void calculateAnnualFee() {
        setAnnualFee(((getIssuePrice() + getDeliveryFee()) * 52));
    }

    public void setDeliveryFee(double deliveryFee) {
        this.deliveryFee = deliveryFee;
    }

    public double getDeliveryFee() {
        return this.deliveryFee;
    }

    @Override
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
        System.out.print("|\n|   Annual fee (with the deliveries): R$ " + dx);
        dx = df.format(getDeliveryFee());
        System.out.println("|\n|   Deliveries: R$ " + dx + "|");
    }
}
