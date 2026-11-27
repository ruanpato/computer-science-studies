import java.text.*;

class WeeklyPublication extends Publication{
	private double taxaEntrega;

	public WeeklyPublication(String nome, double precoExemplar, int codEditora){
		super(nome, precoExemplar, codEditora);
		setTaxaEntrega(precoExemplar);
	}

	public void calcularTaxaEntregas(){
		setTaxaEntrega( (getPrecoExemplar() * 0.05) );
	}

	@Override
	public void calcularAnuidade(){
		setValorAnuidade( ( (getPrecoExemplar() + getTaxaEntrega() ) *52) );
	}

	public void setTaxaEntrega(double taxaEntrega){
		this.taxaEntrega = taxaEntrega;
	}

	public double getTaxaEntrega(){
		return this.taxaEntrega;
	}

	@Override
	public void imprimirDados(){
		DecimalFormat df = new DecimalFormat("0.##");
		String dx;
		dx = df.format(getPrecoExemplar());
		System.out.print("|   Código da editora: " + getCodEditora() + "|\n|   Nome: " + getNome() + "|\n|   Preço do exemplar: R$ " + dx);
		dx = df.format(getValorAnuidade());
		System.out.print("|\n|   Valor anuidade (com as entregas): R$ " + dx);
		dx = df.format(getTaxaEntrega());
		System.out.println("|\n|   Valor das entregas: R$ " + dx + "|");
	}

}