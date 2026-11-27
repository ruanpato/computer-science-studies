import java.util.Scanner;

class JArray {
    public static void main(String[] args) {
        int[] array;
        int arrayLength, i, arraySum = 0, largest, smallest;
        Scanner in = new Scanner(System.in);
        System.out.println("Type a length of your array:");
        arrayLength = in.nextInt();
        array = new int[arrayLength];
        for (i = arrayLength - 1; i >= 0; i--) {
            System.out.println("Type a integer number:");
            array[i] = in.nextInt();
            arraySum += array[i];
        }
        for (i = 0; i < arrayLength; i++) {}

        System.out.println("Value of sum: " + arraySum);
    }
}
