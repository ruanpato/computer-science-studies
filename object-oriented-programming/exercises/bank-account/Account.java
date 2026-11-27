class Account {
    int number;
    String owner;
    double balance;

    public boolean withdraw(double amount) {
        if (amount <= this.balance) {
            this.balance -= amount;
            System.out.printf("Withdrawal made.\nBalance left: R$ %.2f\n", this.balance);
            return true;
        } else {
            System.out.println("Not enough balance.");
            return false;
        }
    }
}
