public class Principal{
	public static void main(String[] args) {
		
		Pessoa pessoa = new Pessoa("Priscila", 15);
		System.out.println(pessoa);
		
		Usuario pessoa2 = new Usuario("Pedro", 18, 12345, "[removed]");
		System.out.println(pessoa2);
		
		pessoa2.comparaIdadeCom(pessoa);
		pessoa2.acessar("[removed]", 12345);
		
	}
}