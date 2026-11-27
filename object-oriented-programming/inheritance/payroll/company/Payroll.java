import java.util.Scanner;

public class Payroll{

	public double calcularFolha(Employee emp){
		double total = 0.0;
		total = emp.definirSalario();
		total = emp.definirBeneficios(total);//chamada polimórfica
		return total;
	}

	public static void main(String[] args) {
		Payroll folha = new Payroll();
		Company company = new Company();
		Employee emp = null;
		while(true){
			System.out.println("1 - Programador");
			System.out.println("2 - Analista");
			System.out.println("3 - Gerente");
			System.out.println("4 - Sair");
			System.out.println("Escolha a opção:");
			Scanner scan = new Scanner(System.in);
			int opcao = scan.nextInt();
			if(opcao == 4)
				System.exit(0);
			switch (opcao) {
				case 1:
					emp = new Programmer();//Upcast
					break;
				case 2:
					emp = new Analyst();//Upcast
					break;
				case 3:
					emp = new Manager();//Upcast
					break;
				default:
					System.out.println("Opção inválida");
			}
		company.registrar(emp);//Passando um objeto que sofreu Upcast
		System.out.println("Salário total: "+folha.calcularFolha(emp));//Passando um objeto que sofreu Upcast
		}
	}
}