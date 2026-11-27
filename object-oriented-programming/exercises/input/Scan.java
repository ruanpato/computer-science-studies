import java.util.Scanner;

class Scan {
    public static void main(String[] args) {
        Scanner inputScanner = new Scanner(System.in);
        int integerNumber;
        double doubleNumber;
        float floatNumber;
        char letter;
        System.out.println(
                "Enter an integer value for X, two values with decimal places for Y and Z respectively and a letter");
        integerNumber = inputScanner.nextInt();
        doubleNumber = inputScanner.nextDouble();
        floatNumber = inputScanner.nextFloat();
        letter = inputScanner.next().charAt(0);
        System.out.println(
                "Value of X = "
                        + integerNumber
                        + ", value of Y = "
                        + doubleNumber
                        + ", value of Z ="
                        + floatNumber
                        + " and the Letter is: "
                        + letter);
    }
}
