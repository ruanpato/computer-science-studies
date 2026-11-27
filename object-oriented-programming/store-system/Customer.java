import java.util.*;

class Customer{
	public String nomeCliente;
	public String cpfCliente;
	public boolean confiabilidadeCliente;
	public String telefoneCliente;

	Scanner in = new Scanner(System.in);

	public Customer(String nomeCliente, String cpfCliente, boolean confiabilidadeCliente, String telefoneCliente){
		this.nomeCliente = nomeCliente;
		this.cpfCliente = cpfCliente;
		this.confiabilidadeCliente = confiabilidadeCliente;
		this.telefoneCliente = telefoneCliente;
	}

	public String toString(){
		String auxFiado = (this.confiabilidadeCliente == true) ? "Sim" : "Não";
		return "\n|   Nome: " + this.nomeCliente + "|\n|   CPF: " + this.cpfCliente
		+ "|\n|   Fiado: " + auxFiado + "|\n|   Telefone: " + this.telefoneCliente + "|\n";
	}

	public void mostraClientes(ArrayList<Customer> clientes){
		int i;
		for (i = 0; i < clientes.size(); i++){
			Customer aux = clientes.get(i);
			String dados = aux.toString();
			System.out.println("\n|   Dados do cliente " + (i+1) + "|" + dados);
		}
	}

	public void mostraCliente(String nomeCli, ArrayList<Customer> clientes){//busca por cnpj
		int find = 0, i;
		for (i = 0; i < clientes.size(); i++){
			Customer aux = clientes.get(i);
			if(aux.nomeCliente.equals(nomeCli)){
				String dados = aux.toString();
				System.out.println("\n|   Dados do cliente " + "|" + dados);
				find++;
			}else{

			}
		}
		if(find == 0)
			System.out.println("|   Cliente não encontrado(a).|");
	}

	public void menuCliente(ArrayList<Customer> clientes){
		int opc;
		do{
			System.out.print("\n\n|   Menu de clientes|\n|   1) Cadastrar um cliente.|\n|   2) Ver todos clientes.|\n|   3) Alterar a confiabilidade de um cliente\n|   0) Voltar ao menu principal.|\n|   1938) Encerrar Programa|\n\n\n");
			opc = in.nextInt();
			switch(opc){
				case 1:
					clientes.add(adicionaCliente(clientes));
					break;
				case 2:
					mostraClientes(clientes);
					break;
				case 3:
					alteraConfiabilidade(clientes);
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

	public Customer adicionaCliente(ArrayList<Customer> clientes){
		String nomeCliente, cpfCliente, telefoneFuncionario, cpfFuncionario;
		int boleaCliente;
		boolean confiabilidadeCliente;
		System.out.print("\n|   Digite os dados novo cliente:|\n|   Nome: ");
		nomeCliente = in.nextLine();
		nomeCliente = in.nextLine();
		System.out.print("|\n|   CPF: ");
		cpfCliente = in.nextLine();
		System.out.print("|\n|   Telefone: ");
		telefoneCliente = in.nextLine();
		System.out.print("|\n|   Pode vender fiado para o cliente(1 para sim ou qualquer outro número para não):");
		boleaCliente = in.nextInt();
		confiabilidadeCliente = (boleaCliente == 1) ? true : false;
		return (new Customer(nomeCliente, cpfCliente, confiabilidadeCliente, telefoneCliente));
	}

	public void alteraConfiabilidade(ArrayList<Customer> clientes){
		int find = 0, i;
		String nomeCli;
		System.out.print("\n\n|   Digite o nome do cliente para alterar a sua confiabilidade nele: ");
		nomeCli = in.nextLine();
		nomeCli = in.nextLine();
		System.out.print("|\n\n\n");
		for (i = 0; i < clientes.size(); i++){
			Customer aux = clientes.get(i);
			if(aux.nomeCliente.equals(nomeCli)){
				mostraCliente(nomeCli, clientes);
				aux.confiabilidadeCliente = (aux.confiabilidadeCliente == true) ? false : true;
				System.out.println("\n\n|   Agora o cliente " + ((aux.confiabilidadeCliente == true) ? "pode" : "não pode mais") + " comprar fiado.\n");
				mostraCliente(nomeCli, clientes);
				find++;
				break;
			}else{

			}
		}
		if(find == 0)
			System.out.println("|   Cliente não encontrado(a).|");
	}

}
