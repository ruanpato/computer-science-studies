import java.util.*;
import java.text.DecimalFormat;

class Bebida{
	public String nomeBebida;
	public String teorAlcoolicoBebida;
	public double quantidadeBebida;//Em ml
	public int estoqueBebida;
	public double preco;

	Scanner in = new Scanner(System.in);

	public Bebida(String nomeBebida, String teorAlcoolicoBebida, double quantidadeBebida, int estoqueBebida,double preco){
		this.nomeBebida = nomeBebida;
		this.teorAlcoolicoBebida = teorAlcoolicoBebida;
		this.quantidadeBebida = quantidadeBebida;
		this.estoqueBebida = estoqueBebida;
		this.preco = preco;
	}

	public boolean confereEstoque(int valor){
		if(valor > this.estoqueBebida)
			return false;
		else
			return true;
	}

	public void menuBebidas(ArrayList<Bebida> bebidas){
		int opc;
		do{
			System.out.print("\n\n|   Menu de bebidas|\n|   1) Cadastrar uma nova bebida.|\n|   2) Vender uma bebida.|\n|   3) Repor estoque de uma bebida.|\n|   4) Ver os dados de todas bebidas cadastradas.|\n|   5) Ver os dados de uma bebida especifica.|\n|   0) Voltar ao menu principal.|\n|   1938) Encerrar Programa|\n\n\n");
			opc = in.nextInt();
			switch(opc){
				case 1:
					bebidas.add(cadastraBebida());
					break;
				case 2:
					vendeBebida(bebidas);
					break;
				case 3:
					compraBebida(bebidas);
					break;
				case 4:
					mostraBebidas(bebidas);
					break;
				case 5:
					mostraBebida(bebidas);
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

	public Bebida cadastraBebida(){
		String nomeBe, teorBe;
		double qntBe, precoBe;
		int estBe;
		System.out.print("\n\n|   Digite os dados da bebida:|\n|   Nome: ");
		nomeBe = in.nextLine();
		nomeBe = in.nextLine();
		System.out.print("|\n|   Teor alcoólico: ");
		teorBe = in.nextLine();
		System.out.print("|\n|   Quantidade (Em ml): ");
		qntBe = in.nextDouble();
		System.out.print("|\n|   Quantidade em estoque: ");
		estBe = in.nextInt();
		System.out.print("|\n|   Preço: $");
		precoBe = in.nextDouble();
		System.out.print("|\n\n\n");
		return new Bebida(nomeBe, teorBe, qntBe, estBe, precoBe);
	}

	public void compraBebida(ArrayList<Bebida> bebidas){
		String nome;
		int i, qnt;
		System.out.print("\n|   Digite o nome da bebida: ");
		nome = in.nextLine();
		nome = in.nextLine();
		System.out.println("|\n");
		for(i = 0; i < bebidas.size(); i++){
			Bebida aux = bebidas.get(i);
			if(aux.nomeBebida.equals(nome)){
				System.out.print("\n\n|   Bebida encontrada, quantidade em estoque: " + aux.estoqueBebida + "|\nQual a quantidade solicitada: ");
				qnt = in.nextInt();
				aux.estoqueBebida += qnt;
				System.out.println("\n\n|   Estoque atualizado com sucesso|\n\n");
			}else{
				System.out.print("\n\n|   Bebida não encontrada.|\n\n\n");
			}
		}
	}

	public void vendeBebida(ArrayList<Bebida> bebidas){
		String nome;
		int i, qnt;
		System.out.print("\n|   Digite o nome da bebida: ");
		nome = in.nextLine();
		nome = in.nextLine();
		System.out.println("|\n");
		for(i = 0; i < bebidas.size(); i++){
			Bebida aux = bebidas.get(i);
			if(aux.nomeBebida.equals(nome)){
				System.out.print("\n\n|   Bebida encontrada, quantidade em estoque: " + aux.estoqueBebida + "|\nQual a quantidade solicitada: ");
				qnt = in.nextInt();
				if(aux.confereEstoque(qnt)){
					DecimalFormat auxFormatValue = new DecimalFormat("0.##");
					String value = auxFormatValue.format((aux.preco*qnt));
					aux.estoqueBebida -= qnt;
					System.out.print("\n\n|   Valor total: " + value + "|\n|   Venda efetuada.|\n\n\n");
				}else{
					System.out.print("\n\n|   Quantidade em estoque inferior a solicitada.|\n|   Quantidade em estoque: " + aux.estoqueBebida + "|\n|   Quantidade solicitada: " + qnt + "|\n|   Venda não efetuada.|\n\n\n");
					break;
				}
			}else{
				System.out.print("\n\n|   Bebida não encontrada.|\n\n\n");
			}
		}
	}

	public String toString(){
		return "\n|   Nome: " + this.nomeBebida + "|\n|   Teor alcoólico: " + this.teorAlcoolicoBebida
		+ "%|\n|   Quantidade: " + this.quantidadeBebida + "ml|\n|   Preço: " + this.preco
		+ "|\n|   Quantidade em estoque: " + this.estoqueBebida + "|\n";
	}

	public void mostraBebidas(ArrayList<Bebida> bebidas){
		int i;
		for (i = 0; i < bebidas.size(); i++){
			Bebida aux = bebidas.get(i);
			String dados = aux.toString();
			System.out.println("\n|   Dados da bebida " + (i+1) + "|" + dados);
		}
	}

	public void mostraBebida(ArrayList<Bebida> bebidas){//busca por cnpj
		int find = 0, i;
		String nomeBe;
		System.out.print("\n\n|   Digite o nome da bebida que deseja ver os dados: ");
		nomeBe = in.nextLine();
		nomeBe = in.nextLine();
		System.out.println("|");
		for (i = 0; i < bebidas.size(); i++){
			Bebida aux = bebidas.get(i);
			if(aux.nomeBebida.equals(nomeBe)){
				String dados = aux.toString();
				System.out.println("\n|   Dados da bebida " + "|" + dados);
				find++;
			}else{

			}
		}
		if(find == 0)
			System.out.println("|   Bebida não encontrada.|");
	}

}
