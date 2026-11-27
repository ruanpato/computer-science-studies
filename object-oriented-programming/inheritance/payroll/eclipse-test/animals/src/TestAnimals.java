public class TestAnimals{

	private static void linhaSepara(){
		System.out.println("------------------------------------------");
	}

	public static void main(String[] args) {
		Animal camelo = new Animal("Camelo","Amarelo","Terra",150,2.0,4);
		Fish tubarao = new Fish("Tubarão","Barbatanas e cauda.",300,1.5);
		Mammal ursoDoCanada = new Mammal("Urso-do-canadá","Vermelho","Mel",180,5,4);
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