import java.util.*;

class Date{
	private int mesData;
	private int diaData;
	private int anoData;

	private Date(int mesData, int diaData, int anoData){
		this.diaData = diaData;
		this.mesData = mesData;
		this.anoData = anoData;
	}

	private void mostraData(){
		System.out.printf("|   Validade: %s:%s:%s|\n", this.dia, this.mes, this.ano);
	}
}