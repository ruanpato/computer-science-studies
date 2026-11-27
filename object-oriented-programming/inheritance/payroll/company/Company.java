public class Company{
	Employee[] emps = new Employee[10]; //Array do tipo da superclasse
	int n = 0;

	public void registrar(Employee emp){ //Recebe um argumento do tipo da superclasse
		emps[n] = emp;
		n++;
	}

}