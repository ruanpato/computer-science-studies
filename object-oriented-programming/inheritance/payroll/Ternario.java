import java.util.*;

class Ternario{
	public static void main(String[] args) {
		int media;
		Scanner in = new Scanner(System.in);
		media = in.nextInt();
		System.out.println(media < 4 ? "Reprovado" : media >= 7 ? "Aprovado" : "Final");
	}
}