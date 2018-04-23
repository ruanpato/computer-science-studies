import java.util.*;

class Teste{
	Scanner in = new Scanner(System.in);
	
	public static void main(String[] args) {
		Scanner in = new Scanner(System.in);
		ArrayList<Publicacao> publicacoes = new ArrayList<>();
		ArrayList<Editora> editoras = new ArrayList<>();
		ArrayList<PublicacaoSemanal> publicacoesSemanais = new ArrayList<>();
		editoras.add(new Editora(1, "Borzz", "11.111.111/1111-11"));
		editoras.add(new Editora(2, "Brazziliense", "22.222.222/2222-22"));
		publicacoes.add(new Publicacao("Analitica do zentido", 15.32, 2));
		Publicacao auxpublicacoes = publicacoes.get( (publicacoes.size()-1) );
		auxpublicacoes.calcularAnuidade();
		publicacoes.add(new Publicacao("Automóvéu", 2.32, 1));
		auxpublicacoes = publicacoes.get( (publicacoes.size()-1) );
		auxpublicacoes.calcularAnuidade();
		publicacoesSemanais.add(new PublicacaoSemanal("What é MarkZismu", 0, 2));
		PublicacaoSemanal auxpublicacoesSemanais = publicacoesSemanais.get( (publicacoesSemanais.size()-1) );
		auxpublicacoesSemanais.calcularTaxaEntregas();
		auxpublicacoesSemanais.calcularAnuidade();
		publicacoesSemanais.add(new PublicacaoSemanal("Engenharia da Engenharia", 1000.32, 1));
		auxpublicacoesSemanais = publicacoesSemanais.get( (publicacoesSemanais.size()-1) );
		auxpublicacoesSemanais.calcularTaxaEntregas();
		auxpublicacoesSemanais.calcularAnuidade();
		Teste auxInterface = new Teste();
		int opt;
		do{
			System.out.println("|MENU DE OPÇÕES|\n|   (1) Cadastrar uma publicação mensal.|\n|   (2) Cadastrar uma publicação semanal.|\n|   (3) Cadastrar uma editora.|\n|   (4) Mostrar todas publicações mensais.|\n|   (5) Mostrar todas publicações semanais.|\n|   (6) Mostrar todas publicações.|\n|   (7) Mostrar todas editoras.|\n|   (0) Encerrar.|");
			opt = in.nextInt();
			switch(opt){
				case 1:
					auxInterface.limpaConso();
					auxInterface.cadastraPublicacao(publicacoes, editoras);
				break;
				case 2:
					auxInterface.limpaConso();
					auxInterface.cadastraPublicacaoSemanal(publicacoesSemanais, editoras);
				break;
				case 3:
					auxInterface.limpaConso();
					auxInterface.cadastraEditora(editoras);
				break;
				case 4:
					auxInterface.limpaConso();
					auxInterface.displayPublicacoes(publicacoes, publicacoesSemanais, editoras, opt);
				break;
				case 5:
					auxInterface.limpaConso();
					auxInterface.displayPublicacoes(publicacoes, publicacoesSemanais, editoras, opt);
				break;
				case 6:
					auxInterface.limpaConso();
					auxInterface.displayPublicacoes(publicacoes, publicacoesSemanais, editoras, opt);
				break;
				case 7:
					auxInterface.limpaConso();
					auxInterface.displayEditoras(editoras);
				break;
				case 0:
					System.out.println("\n\n|   Encerrado programa...|\n\n");
					System.exit(0);
				break;
				default:
					System.out.println("\n\n\n|   Opção inválida!|\n");
			}
		}while(opt != 0);

	}

	public void displayEditoras(ArrayList<Editora> editoras){
		int j;
		if( ((editoras.size()) != 0) ? true : false ){
			System.out.println("\n\n|   EDITORAS: |\n------------------------------");
			for (j = 0; j < editoras.size(); j++){
				Editora auxEditoras = editoras.get(j);
				System.out.print("|   Código: " + auxEditoras.getCodEditora() + "|\n|   Nome: " + auxEditoras.getNome() + "|\n|   CNPJ: " + auxEditoras.getCNPJ() + "|\n------------------------------\n");
			}
		}else{
			System.out.println("\n\n|   Não há editoras cadastradas.|\n");
		}
	}

	public void displayPublicacoes(ArrayList<Publicacao> publicacoes, ArrayList<PublicacaoSemanal> publicacoesSemanais, ArrayList<Editora> editoras, int opc){
		int i, j;
		if( ((publicacoes.size() + publicacoesSemanais.size()) != 0) ? true : false ){
			System.out.println("\n\n|   Publicacoes: \n------------------------------");
			if(opc == 4 || opc == 6){
				if(opc == 6)
					System.out.println("PUBLICAÇÕES MENSAIS: ");
				for (i = 0; i < publicacoes.size(); i++){
					Publicacao auxpublicacoes = publicacoes.get(i);
					auxpublicacoes.imprimirDados();
					for (j = 0; j < editoras.size(); j++){
						Editora auxEditoras = editoras.get(j);
						if(auxEditoras.getCodEditora() == auxpublicacoes.getCodEditora())
							System.out.print("|   Editora: " + auxEditoras.getNome() + "|\n");
					}
					System.out.println("------------------------------");
				}
				if( (publicacoes.size() == 0) ? true : false )
					System.out.println("\n|   Não há publicacoes mensais cadastrados.|\n------------------------------\n");
			}
			if(opc == 5 || opc == 6){
				if(opc == 6)
					System.out.println("PUBLICAÇÕES SEMANAIS: ");
				for (i = 0; i < publicacoesSemanais.size(); i++){
					PublicacaoSemanal auxpublicacoesSemanais = publicacoesSemanais.get(i);
					auxpublicacoesSemanais.imprimirDados();
					for (j = 0; j < editoras.size(); j++){
						Editora auxEditoras = editoras.get(j);
						if(auxEditoras.getCodEditora() == auxpublicacoesSemanais.getCodEditora())
							System.out.print("|   Editora: " + auxEditoras.getNome() + "|\n");
					}
					System.out.println("------------------------------");
				}
				if( (publicacoesSemanais.size() == 0) ? true : false )
					System.out.println("\n|   Não há publições semanais cadastradas.|\n------------------------------\n");
			}
		}else{
			System.out.println("\n\n|   Não há publicações cadastradas.|\n");
		}
	}

	public void cadastraPublicacaoSemanal(ArrayList<PublicacaoSemanal> publicacoesSemanais, ArrayList<Editora> editoras){
		String nome;
		double precoExemplar, valorAnuidade;
		int codEditora;
		System.out.print("\n\n|   Cadastrar Publicação|\n|   Digite o nome. |\n->");
		nome = in.nextLine();
		System.out.print("|   Digite o preço do exemplar. |\n->");
		precoExemplar = in.nextDouble();
		do{
			System.out.print("|   Digite o código da editora. |\n->");
			codEditora = in.nextInt();
			if(codEditora == -1)
				break;
			if(verificaCodEditora(editoras, codEditora) == false)
				System.out.println("\n\n|   Editora não cadastrada!|\n|  Caso deseje cancelar o cadastro digite -1|");
		}while(verificaCodEditora(editoras, codEditora) != true);
		if(codEditora != -1){
			publicacoesSemanais.add(new PublicacaoSemanal(nome, precoExemplar, codEditora));
			PublicacaoSemanal auxpublicacoesSemanais = publicacoesSemanais.get( (publicacoesSemanais.size()-1) );
			auxpublicacoesSemanais.calcularTaxaEntregas();
			auxpublicacoesSemanais.calcularAnuidade();
		}
	}


	public void cadastraPublicacao(ArrayList<Publicacao> publicacoes,ArrayList<Editora> editoras){
		String nome;
		double precoExemplar, valorAnuidade;
		int codEditora;
		System.out.print("\n\n|   Cadastrar Publicação|\n|   Digite o nome. |\n->");
		nome = in.nextLine();
		System.out.print("|   Digite o preço do exemplar. |\n->");
		precoExemplar = in.nextDouble();
		do{
			System.out.print("|   Digite o código da editora. |\n->");
			codEditora = in.nextInt();
			if(codEditora == -1)
				break;
			if(verificaCodEditora(editoras, codEditora) == false){
				System.out.println("\n\n|   Editora não cadastrada!|\n|  Caso deseje cancelar o cadastro digite -1|");
			}
		}while(verificaCodEditora(editoras, codEditora) != true);
		if(codEditora != -1){
			publicacoes.add(new Publicacao(nome, precoExemplar, codEditora));
			Publicacao auxpublicacoes = publicacoes.get( (publicacoes.size()-1) );
			auxpublicacoes.calcularAnuidade();
		}
	}

	public void cadastraEditora(ArrayList<Editora> editoras){
		int aux = 0, cod;
		String nome, cnpj;
		do{
			System.out.print("\n\n\n|   Digite o código da editora.|\n->");
			cod = in.nextInt();
			if(cod == -1)
				System.out.print("\n\n\n|   Código inválido! Código -1 reservado pelo sistema.\n");
			else
				aux = 1;
		}while(aux == 0);
		System.out.print("|   Digite o nome da editora.|\n-> ");
		nome = in.nextLine();
		nome = in.nextLine();
		System.out.print("|   Digite o CNPJ da editora.|\n-> ");
		cnpj = in.nextLine();
		if(cod != -1 && (verificaCodEditora(editoras, cod) == false ? true : false))
			editoras.add(new Editora(cod, nome, cnpj));
		else
			System.out.print("\n\n\n|   Código inválido!|\n\n");
	}

	public boolean verificaCodEditora(ArrayList<Editora> editoras, int codEditora){
		boolean rslt;
		for(int i = 0; i < editoras.size(); i++){
			Editora aux = editoras.get(i);
			if(aux.getCodEditora() == codEditora)
				return true;
		}
		return false;
	}

	public void limpaConso(){/*
		if(System.getProperty("os.name").equals("Linux"))
			Runtime.getruntime.exec("clear");
		else
			Runtime.getruntime.exec("cls");*/
	    System.out.print("\033[H\033[2J");  
    	System.out.flush();  
	}

}