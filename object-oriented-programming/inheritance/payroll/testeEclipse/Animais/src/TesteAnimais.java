public class TesteAnimais{

	private static void linhaSepara(){
		System.out.println("------------------------------------------");
	}

	public static void main(String[] args) {
		Animal camelo = new Animal("Camelo","Amarelo","Terra",150,2.0,4);
		Peixe tubarao = new Peixe("Tubarão","Barbatanas e cauda.",300,1.5);
		Mamifero ursoDoCanada = new Mamifero("Urso-do-canadá","Vermelho","Mel",180,5,4);
		System.out.println("Zoo:");
		linhaSepara();
		camelo.dados();
		linhaSepara();
		tubarao.dados();
		linhaSepara();
		ursoDoCanada.dados();
		linhaSepara();
	}
}