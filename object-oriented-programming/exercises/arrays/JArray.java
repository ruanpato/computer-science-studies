import java.util.Scanner;

class JArray{
	public static void main(String[] args) {
		int[] vet;
		int tamVet,i,somaVet=0,maior,menor;
		Scanner in = new Scanner(System.in);
		System.out.println("Type a length of your array:");
		tamVet = in.nextInt();
		vet = new int[tamVet];
		for(i=tamVet-1;i>=0;i--){
			System.out.println("Type a integer number:");
			vet[i] = in.nextInt();
			somaVet += vet[i];
		}
		for (i=0;i<tamVet;i++){
			
		}
		System.out.println("Value of sum: "+somaVet);
	}
}