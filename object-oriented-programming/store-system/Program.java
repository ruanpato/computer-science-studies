import java.util.*;

class Program{

	public static void main(String[] args) {
		Scanner in = new Scanner(System.in);
		int choi;
		ArrayList<Drink> bebidas = new ArrayList<>();
		ArrayList<Customer> clientes = new ArrayList<>();
		ArrayList<Employee> bodegueiros = new ArrayList<>();
		Drink auxBeb = new Drink("Whisky", "48.8", 900, 15, 300.5);
		bebidas.add(auxBeb);
		bebidas.add(new Drink("Mixtus Artis Cabernet Sauvignon Merlot 2017", "11,5", 750, 41, 21.99));
		bebidas.add(new Drink("Corote", "100", 500, 150, 1.5));
		Customer auxCli = new Customer("Coltrane", "000.000.000-00", true, "+1-001-709-1967");
		clientes.add(auxCli);
		clientes.add(new Customer("Charlie Sheen", "123-456-789-10", false, "+1-911-910-9798"));
		clientes.add(new Customer("Palindrumus sumurdnilaP", "0123-456-654-3210", true, "+1221-5555-1221"));
		Employee auxFun = new Employee("Ada Crosby", "Bodegueiro", "+44-20-7946-0963", "000.000.000-00", 101218.15, "14/08/1977");
		bodegueiros.add(auxFun);
		bodegueiros.add(new Employee("Albert Armstrong", "Bodegueiro", "+49-00-000-00000", "000.000.000-00", 140418.79, "06/06/1971"));
		bodegueiros.add(new Employee("Alan Martin", "Bodegueiro", "+44-20-1954-1995", "000.000.000-00", 230619.12, "25/12/1995"));
		Company bodega = new Company("Bodega do Joãozin", "00.000.000/0001-00", "+55-00 0000-0000");

		do{
			System.out.print("\n\n|   Menu principal|\n|   1) Menu de bebidas.|\n|   2) Menu de clientes.|\n|   3) Menu de funcionários.|\n|   0) Sair|\n\n\n");
			choi = in.nextInt();
			switch(choi){
				case 1:
					auxBeb.menuBebidas(bebidas);
					break;
				case 2:
					auxCli.menuCliente(clientes);
					break;
				case 3:
					auxFun.menuFuncionarios(bodegueiros);
					break;
				case 0:
					System.out.println("\n\n|   Saindo...|\n\n");
					System.exit(0);
					break;
				default:
					System.out.println("\n\n|   Opção inválida|\n\n");
			}
		}while(choi != 0);
	}
}
