public class Person{
	protected int idade;
	protected String nome;
	
	
	public Person(String nome, int idade){
		this.idade=idade;
		this.nome=nome;
	}

	@Override
	public String toString(){
		return "Idade: "+this.idade+" Nome: "+this.nome;
	}
	
	public void comparaIdadeCom(Person pp){
		if(this.idade > pp.idade)
			System.out.println(this.nome+" é mais velho!");
		else
			System.out.println(pp.nome+" é mais velho!");
	}
	
}