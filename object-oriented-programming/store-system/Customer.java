/** Someone who buys from the store, and whether the store lets them pay later. */
class Customer implements Printable {
    public String customerName;
    public String customerCpf;
    public boolean customerReliability;
    public String customerPhone;

    public Customer(
            String customerName,
            String customerCpf,
            boolean customerReliability,
            String customerPhone) {
        this.customerName = Require.name("name of a customer", customerName);
        this.customerCpf = customerCpf;
        this.customerReliability = customerReliability;
        this.customerPhone = customerPhone;
    }

    @Override
    public String kind() {
        return "Customer";
    }

    @Override
    public String name() {
        return customerName;
    }

    @Override
    public String summary() {
        return customerReliability ? "buys on credit" : "pays up front";
    }

    public String toString() {
        String auxCredit = (this.customerReliability == true) ? "Yes" : "No";
        return "\n|   Name: "
                + this.customerName
                + "|\n|   CPF: "
                + this.customerCpf
                + "|\n|   On credit: "
                + auxCredit
                + "|\n|   Phone: "
                + this.customerPhone
                + "|\n";
    }
}
