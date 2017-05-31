public class Empresa{
	Empregado[] emps = new Empregado[10]; //Array do tipo da superclasse
	int n = 0;

	public void registrar(Empregado emp){ //Recebe um argumento do tipo da superclasse
		emps[n] = emp;
		n++;
	}

}