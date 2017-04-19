import java.util.*;

public class Programa{
	/*Necessidades: Gerenciar funcionários, Gerenciar bebidas, Efetuar venda
	Gerenciar funcionários: Cadastrar funcionários, listar funcionários, informação de determinado funcionário.
	Gerenciar bebidas: Cadastrar bebidas, listar bebidas, informação de determinada bebida.
	Gerenciar clientes: Cadastrar clientes, listar clientes, informação de determinado cliente.
	Efetuar venda: Listar cliente*/

	public static void main(String[] args) {
		Scanner input = new Scanner(System.in);
		Empresa bodega = new Empresa("Bodega do Moacir","26.789.654./0002-55");

		Funcionario funcionario = new Funcionario("Manoel","Av. Getulio Vargas, 200 - Chapecó - Santa Catarina","[removed]");
		bodega.contrata(funcionario);

		funcionario = new Funcionario("Joaquim","Av. Fernando Machado, 200 - Chapecó - Santa Catarina","[removed]");
		bodega.contrata(funcionario);
		
		funcionario = new Funcionario("Agenor","Av. Nereu Ramos, 200 - Chapecó - Santa Catarina","[removed]");
		bodega.contrata(funcionario);	
		int opcaoMenu=0;

		while(opcaoMenu!=5){
			System.out.println("1. Efetuar venda\n2. Gerenciar funcionários\n3. Gerenciar bebidas\n4. Gerenciar clientes\n5. Sair");
			opcaoMenu = input.nextInt();
			if(opcaoMenu==1){
				System.out.println("Qual bebida deseja vender ?");

			}else if(opcaoMenu==2){
				System.out.println("1.Cadastrar funcionário\n2. Listar funcionários\n3. Informação sobre determinado funcionário(digite o código do funcionário)");
				if(opcaoMenu==1){
					funcionario.nomeFuncionario = input.nextLine();
					funcionario.enderecoFuncionario = input.nextLine();
					funcionario.emailFuncionario = input.nextLine();
					bodega.contrata(funcionario);

				}else if(opcaoMenu==2){
					bodega.mostra();
				}else if(opcaoMenu==3){
					
				}else{
					System.out.println("Opção inválida");
				}
			}else if(opcaoMenu==3){
				System.out.println("1.Cadastrar bebida\n2. Listar bebidas\n3. Informações sobre determinada bebida(digite o nome da bebida)");
				if(opcaoMenu==1){
					
				}else if(opcaoMenu==2){
					
				}else if(opcaoMenu==3){

				}else{
					System.out.println("Opção inválida");
				}

			}else if(opcaoMenu==4){
				System.out.println("1.Cadastrar cliente\n2. Listar clientes\n3. Informações sobre determinado cliente(digite o código do funcionário)");

			}else if(opcaoMenu==5){
				System.out.println("Saindo...");
				break;
			}else{
				System.out.println("Opção inválida");
			}
		}
	}
}