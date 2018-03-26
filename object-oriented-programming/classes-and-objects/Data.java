import java.util.*;

class Data{
	private int mesData;
	private int diaData;
	private int anoData;

	private Data(int mesData, int diaData, int anoData){
		this.diaData = diaData;
		this.mesData = mesData;
		this.anoData = anoData;
	}

	private void mostraData(){
		System.out.printf("|   Validade: %s:%s:%s|\n", this.dia, this.mes, this.ano);
	}
}