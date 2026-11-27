import java.util.Scanner;

class Program {
    public static void main(String[] args) {
        Account a1 = new Account();
        Scanner in = new Scanner(System.in);
        int deposit = 0, option = -1;
        double withdrawal;

        System.out.println("Enter the account number");
        a1.number = in.nextInt();
        in.nextLine();

        System.out.println("Enter your name");
        a1.owner = in.nextLine();

        System.out.println("Enter your balance");
        a1.balance = in.nextDouble();

        System.out.println("Account number: " + a1.number);
        System.out.println("Name: " + a1.owner);
        System.out.printf("Balance: R$ %.2f\n", a1.balance);

        do {
            // Options menu
            System.out.println(
                    "To carry out an operation enter its number:\n1 - Withdraw\n2 - Deposit\n6 - Exit");
            option = in.nextInt();

            // Withdrawal:
            if (option == 1) {
                System.out.println("Enter an amount to withdraw");
                withdrawal = in.nextDouble();
                if (withdrawal > 0) {
                    a1.withdraw(withdrawal);
                } else {
                    System.out.println("Invalid amount!!");
                }
            }

            // Deposit
            else if (option == 2) {

            }

            // Exit
            else if (option == 6) {
                System.out.println("Exiting...\nThank you very much for using our services");
            }
        } while (option != 6);
    }
}
