import java.util.*;

class TesteAnimais{
	Scanner in = new Scanner(System.in);

	public void displayZoo(ArrayList<Animal> animais, ArrayList<Mamifero> mamiferos, ArrayList<Peixe> peixes, int opc){
		int i;
		if( ((animais.size() + mamiferos.size() + peixes.size()) != 0) ? true : false ){
			System.out.println("\n\n|   Zoo: \n------------------------------");
			if(opc == 3 || opc == 6){
				for (i = 0; i < animais.size(); i++){
					Animal auxAnimais = animais.get(i);
					auxAnimais.dados();
					System.out.println("------------------------------");
				}
				if( (animais.size() == 0) ? true : false )
					System.out.println("\n|   Não há animais cadastrados.|\n------------------------------\n");
			}
			if(opc == 4 || opc == 6){
				for (i = 0; i < mamiferos.size(); i++){
					Mamifero auxMamiferos = mamiferos.get(i);
					auxMamiferos.dados();
					System.out.println("------------------------------");
				}
				if( (mamiferos.size() == 0) ? true : false )
					System.out.println("\n|   Não há mamíferos cadastrados.|\n------------------------------\n");
			}
			if(opc == 5 || opc == 6){
				for (i = 0; i < peixes.size(); i++){
					Peixe auxPeixes = peixes.get(i);
					auxPeixes.dados();
					System.out.println("------------------------------");
				}
				if( (peixes.size() == 0) ? true : false )
					System.out.println("\n|   Não há mamíferos cadastrados.|\n------------------------------\n");
			}
		}else{
			System.out.println("\n\n|   Não há animais cadastrados.|\n");
		}
	}

	public void limpaConso(){/*
		if(System.getProperty("os.name").equals("Linux"))
			Runtime.getruntime.exec("clear");
		else
			Runtime.getruntime.exec("cls");*/
	    System.out.print("\033[H\033[2J");  
    	System.out.flush();  
	}

	public void menuCadastroAnimal(ArrayList<Animal> animais, ArrayList<Mamifero> mamiferos, ArrayList<Peixe> peixes, TesteAnimais auxInterface){
		int opt, comprimento, patas;
		String nome, cor, ambienteOrAlimentoOrCaracteristica;
		double velocidade;
		do{
			System.out.print("\n\n|   MENO DE CADASTRO|\n|   (1) Cadastrar um Animal.|\n|   (2) Cadastrar um mamífero.|\n|   (3) Cadastrar um peixe.|\n|   (0) Voltar ao menu anterior|\n|   (1945) Encerrar programa.\n->");
			opt = in.nextInt();
			switch(opt){
				case 1:
					auxInterface.limpaConso();
					System.out.print("\n|   Nome:\n->");
					nome = in.nextLine();
					nome = in.nextLine();
					System.out.print("|   Cor:\n->");
					cor = in.nextLine();
					System.out.print("|   Ambiente:\n->");
					ambienteOrAlimentoOrCaracteristica = in.nextLine();
					System.out.print("|   Comprimento:\n->");
					comprimento = in.nextInt();
					System.out.print("|   Velocidade:\n->");
					velocidade = in.nextDouble();
					System.out.print("|   Patas:\n->");
					patas = in.nextInt();
					animais.add(new Animal(nome, cor, ambienteOrAlimentoOrCaracteristica, comprimento, velocidade, patas));
				break;
				case 2:
					auxInterface.limpaConso();
					System.out.print("\n|   Nome:\n->");
					nome = in.nextLine();
					nome = in.nextLine();
					System.out.print("|   Cor:\n->");
					cor = in.nextLine();
					System.out.print("|   Alimento:\n->");
					ambienteOrAlimentoOrCaracteristica = in.nextLine();
					System.out.print("|   Comprimento:\n->");
					comprimento = in.nextInt();
					System.out.print("|   Velocidade:\n->");
					velocidade = in.nextDouble();
					System.out.print("|   Patas:\n->");
					patas = in.nextInt();
					mamiferos.add(new Mamifero(nome, cor, ambienteOrAlimentoOrCaracteristica, comprimento, velocidade, patas));
				break;
				case 3:
					auxInterface.limpaConso();
					System.out.print("\n|   Nome:\n->");
					nome = in.nextLine();
					nome = in.nextLine();
					System.out.print("|   Caracteristica:\n->");
					ambienteOrAlimentoOrCaracteristica = in.nextLine();
					System.out.print("|   Comprimento:\n->");
					comprimento = in.nextInt();
					System.out.print("|   Velocidade:\n->");
					velocidade = in.nextDouble();
					peixes.add(new Peixe(nome, ambienteOrAlimentoOrCaracteristica, comprimento, velocidade));
				break;
				case 0:
					auxInterface.limpaConso();
				break;
				case 1945:
					System.exit(0);
				break;
				default:
					System.out.println("\n\n\n|   Opção inválida.|\n");
			}
		}while(opt != 0);
	}

	public void menuRemocaoAnimal(ArrayList<Animal> animais, ArrayList<Mamifero> mamiferos, ArrayList<Peixe> peixes, TesteAnimais auxInterface){
		int opt, i, hlp;
		String nome;
		do{
			hlp = 0;
			System.out.print("\n\n|   MENO DE CADASTRO|\n|   (1) Remover um Animal.|\n|   (2) Remover um mamífero.|\n|   (3) Remover um peixe.|\n|   (0) Voltar ao menu anterior|\n|   (1945) Encerrar programa.\n->");
			opt = in.nextInt();
			switch(opt){
				case 1:
					System.out.print("\n\n|   Digite o nome do animal que deseja remover do Zoo.|\n->");
					nome = in.nextLine();
					nome = in.nextLine();
					for (i = 0; i < animais.size(); i++){
						Animal auxAnimais = animais.get(i);
						if (auxAnimais.getNome().equals(nome)){
							System.out.println("\n\n\n");
							auxAnimais.dados();
							animais.remove(auxAnimais);
							System.out.println("|   Removido com sucesso!|\n");
							break;
						}else{
							hlp = 1;
						}
					}
					if(hlp != 0)
						System.out.println("\n\n\n|   Animal não encontrado!|\n");
				break;
				case 2:
					System.out.print("\n\n|   Digite o nome do mamífero que deseja remover do Zoo.|\n->");
					nome = in.nextLine();
					nome = in.nextLine();
					for (i = 0; i < mamiferos.size(); i++){
						Mamifero auxMamiferos = mamiferos.get(i);
						if (auxMamiferos.getNome().equals(nome)){
							System.out.println("\n\n\n");
							auxMamiferos.dados();
							mamiferos.remove(auxMamiferos);
							System.out.println("|   Removido com sucesso!|\n");
							break;
						}else{
							hlp = 1;
						}
					}
					if(hlp != 0)
						System.out.println("\n\n\n|   Animal não encontrado!|\n");
				break;
				case 3:
					System.out.print("\n\n|   Digite o nome do mamífero que deseja remover do Zoo.|\n->");
					nome = in.nextLine();
					nome = in.nextLine();
					for (i = 0; i < peixes.size(); i++){
						Peixe auxPeixes = peixes.get(i);
						if (auxPeixes.getNome().equals(nome)){
							System.out.println("\n\n\n");
							auxPeixes.dados();
							peixes.remove(auxPeixes);
							System.out.println("|   Removido com sucesso!|\n");
							break;
						}else{
							hlp = 1;
						}
					}
					if(hlp != 0)
						System.out.println("\n\n\n|   Animal não encontrado!|\n");
				break;
				case 0:
					auxInterface.limpaConso();
				break;
				case 1945:
					System.exit(0);
				break;
				default:
					System.out.println("\n\n\n|   Opção inválida.|\n");
			}
		}while(opt != 0);
	}

	public static void main(String[] args) {
		Scanner in = new Scanner(System.in);
		ArrayList<Animal> animais = new ArrayList<>();
		ArrayList<Mamifero> mamiferos = new ArrayList<>();
		ArrayList<Peixe> peixes = new ArrayList<>();
		TesteAnimais auxInterface = new TesteAnimais();
		animais.add(new Animal("Camelo", "Amarelo", "Terra", 150, 2.5, 4));
		mamiferos.add(new Mamifero("Urso-do-canadá", "Vermelho", "Terra", 180, 0.5, 4));
		peixes.add(new Peixe("Tubarão", "Barbatanas e cauda.", 300, 1.5));
		int opc = 1;
		do{
			System.out.print("\n\n|   MENU DE OPÇÕES|\n|   (1) Adicionar animal ao zoológico.|\n|   (2) Remover um animal do Zoo.|\n|   (3) Exibir todos animais cadastrados.|\n|   (4) Exibir todos mamiferos cadastrados.|\n|   (5) Exibir todos peixes cadastrados.|\n|   (6) Exibir todos os seres cadastrados no Zooloógico.|\n|   (0) Sair.\n->");
			opc = in.nextInt();
			switch(opc){
				case 1:
					auxInterface.limpaConso();
					auxInterface.menuCadastroAnimal(animais, mamiferos, peixes, auxInterface);
				break;
				case 2:
					auxInterface.limpaConso();
					auxInterface.menuRemocaoAnimal(animais, mamiferos, peixes, auxInterface);
				break;
				case 3:
					auxInterface.limpaConso();
					auxInterface.displayZoo(animais, mamiferos, peixes, opc);
				break;
				case 4:
					auxInterface.limpaConso();
					auxInterface.displayZoo(animais, mamiferos, peixes, opc);
				break;
				case 5:
					auxInterface.limpaConso();
					auxInterface.displayZoo(animais, mamiferos, peixes, opc);
				break;
				case 6:
					auxInterface.limpaConso();
					auxInterface.displayZoo(animais, mamiferos, peixes, opc);
				break;
				case 0:
					System.out.println("\n\n\n|   Saindo...|\n\n");
					System.exit(0);
				break;
				default:
					System.out.println("\n\n\n|   Opção inválida.|\n\n");
			}
		}while(opc != 0);
	}

}