import java.util.Scanner;
class Scan{
	public static void main(String[] Args){
		Scanner nomeEntrada = new Scanner(System.in);
		int integerNumber;
		double doubleNumber;
		float floatNumber;
		char letter;
		System.out.println("Informe um valor inteiro para X, dois valores com casas decimais para Y e Z respectivamente e uma letra");
		integerNumber= nomeEntrada.nextInt();
		doubleNumber= nomeEntrada.nextDouble();
		floatNumber= nomeEntrada.nextFloat();
		letter= nomeEntrada.next().charAt(0);
		System.out.println("Valor de X = "+integerNumber+", valor de Y = "+doubleNumber+", valor de Z ="+floatNumber+" e a Letra é: "+letter);
	}
}
