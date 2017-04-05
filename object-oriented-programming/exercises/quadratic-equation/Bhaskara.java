class Bhaskara{
	int a,b,c;

	public Bhaskara(int a,int b,int c){
		this.a=a;
		this.b=b;
		this.c=c;
	}

	public void calculaBhaskara(int a, int b, int c){
		double delta,r1,r2;
		delta = Math.sqrt( (this.b * this.b) -4*this.a*this.c );
		r1 = (-b-delta)/2*this.a;
		r2 = (-b+delta)/2*this.a;
	}

	public void imprimeRaizes(){
		double delta,r1,r2;
		delta = Math.sqrt( (this.b * this.b) -4*this.a*this.c );
		r1 = (-b-delta)/2*this.a;
		r2 = (-b+delta)/2*this.a;
		System.out.println("Raízes: "+r1+", "+r2+".");
	}


}