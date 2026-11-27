public class Main{
	public static void main(String[] args) {
		
		Person pessoa = new Person("Priscila", 15);
		System.out.println(pessoa);
		
		User pessoa2 = new User("Pedro", 18, 12345, "[removed]");
		System.out.println(pessoa2);
		
		pessoa2.comparaIdadeCom(pessoa);
		pessoa2.acessar("[removed]", 12345);
		
	}
}