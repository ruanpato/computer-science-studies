import java.util.*;

class Funcionario{
	public static int seqIdFuncionario = 0;
	public int idFuncionario;
	public String nomeFuncionario;
	public String cargoFuncionario;
	public String telefoneFuncionario;
	public String cpfFuncionario;
	public double salarioFuncionario;
	public String dataContratacao;

	Scanner in = new Scanner(System.in);

	public Funcionario(String nomeFuncionario, String cargoFuncionario, String telefoneFuncionario, String cpfFuncionario, double salarioFuncionario, String dataContratacao){
		this.idFuncionario = this.seqIdFuncionario++;
		this.nomeFuncionario = nomeFuncionario;
		this.cargoFuncionario = cargoFuncionario;
		this.telefoneFuncionario = telefoneFuncionario;
		this.cpfFuncionario = cpfFuncionario;
		this.salarioFuncionario = salarioFuncionario;
		this.dataContratacao = dataContratacao;
	}

	public String toString(){
		return "\n|   ID: " + this.idFuncionario + "|\n|   Nome: " + this.nomeFuncionario
		+ "|\n|   Cargo: " + this.cargoFuncionario + "|\n|   Telefone: " + this.telefoneFuncionario
		+ "|\n|   CPF: " + this.cpfFuncionario + "|\n|   Salário: " + this.salarioFuncionario
		+ "|\n|   Data de contratação: " + this.dataContratacao + "|\n";
	}

	public void mostraFuncionarios(ArrayList<Funcionario> bodegueiros){
		int i;
		for(i = 0; i < bodegueiros.size(); i++){
			Funcionario aux = bodegueiros.get(i);
			String dados = aux.toString();
			System.out.println("\n|   Dados do funcionário " + (i+1) + "|" + dados);
		}
	}

	public void menuFuncionarios(ArrayList<Funcionario> funcionarios){
		int opc;
		do{
			System.out.print("\n\n|   Menu de funcionários|\n|   1) Cadastrar um funcionário.|\n|   2) Ver todos funcionários.|\n|   0) Voltar ao menu principal.|\n|   1938) Encerrar Programa|\n\n\n");
			opc = in.nextInt();
			switch(opc){
				case 1:
					funcionarios.add(contrataFuncionario(funcionarios));
					break;
				case 2:
					mostraFuncionarios(funcionarios);
					break;
				case 0:

					break;
				case 1938:
					System.out.println("\n\n|   Saindo...|\n\n");
					System.exit(0);
					break;
				default:
					System.out.println("\n\n|   Opção inválida|\n\n");
			}
		}while(opc != 0);
	}

	public Funcionario contrataFuncionario(ArrayList<Funcionario> bodegueiros){
		String nomeFuncionario, cargoFuncionario, telefoneFuncionario, cpfFuncionario, dataContratacao;
		double salarioFuncionario;
		System.out.print("\n|   Digite os dados novo funcionário:|\n|   Nome: ");
		nomeFuncionario = in.nextLine();
		nomeFuncionario = in.nextLine();
		System.out.print("|\n|   Cargo: ");
		cargoFuncionario = in.nextLine();
		System.out.print("|\n|   Telefone: ");
		telefoneFuncionario = in.nextLine();
		System.out.print("|\n|   CPF: ");
		cpfFuncionario = in.nextLine();
		System.out.print("|\n|   Salário: ");
		salarioFuncionario = in.nextDouble();
		System.out.println("|\n|   Data de contratação: ");
		dataContratacao = in.nextLine();
		dataContratacao = in.nextLine();
		System.out.println("|");
		return (new Funcionario(nomeFuncionario, cargoFuncionario, telefoneFuncionario, cpfFuncionario, salarioFuncionario, dataContratacao));
	}


}
