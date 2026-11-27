import java.util.Scanner;

class Program{
	public static void main(String[] args){
		Account c1=new Account();
		Scanner in = new Scanner(System.in);
		int deposito=0,opcoes=-1;
		double saque;

		System.out.println("Digite o número da conta");
		c1.numero = in.nextInt();
		in.nextLine();
		
		System.out.println("Digite seu nome");
		c1.dono = in.nextLine();
		
		System.out.println("Digite seu saldo");
		c1.saldo = in.nextDouble();
		
		System.out.println("Número da conta: "+c1.numero);
		System.out.println("Nome: "+c1.dono);
		System.out.printf("Saldo: R$ %.2f\n",c1.saldo);

			do{
				//Menu de opções
				System.out.println("Para realizar uma operação digite o seu número respectivo:\n1 - Saque\n2 - Depósito\n6 - Sair");
				opcoes = in.nextInt();

				//Saque:
				if(opcoes==1){
					System.out.println("Digite um valor para saque");
					saque = in.nextDouble();	
					if(saque>0){
						c1.sacar(saque);
					}else{
						System.out.println("Valor inválido!!");
					}
				}

				//Depósito
				else if(opcoes==2){

				}

				//Saída
				else if(opcoes==6){
					System.out.println("Saindo...\nMuito obrigado por utilizar nossos serviços");
				}
			}while(opcoes!=6);
	}
}
