import java.util.*;

class Laboratorio{
	private static int seqLaboratorio = 0;
	private int codLaboratorio;
	private String nomeFantasiaLaboratorio;
	private String razaoSocialLaboratorio;
	private String cnpjLaboratorio;
	private String inscricaoEstadualLaboratorio;
	private String enderecoLaboratorio;
	private String telefoneLaboratorio;
	
	private Laboratorio(String nomeFantasiaLaboratorio, String razaoSocialLaboratorio, String cnpjLaboratorio, String inscricaoEstadualLaboratorio, String enderecoLaboratorio, String telefoneLaboratorio){
		this.codLaboratorio = seqLaboratorio++;
		this.nomeFantasiaLaboratorio = nomeFantasiaLaboratorio;
		this.razaoSocialLaboratorio = razaoSocialLaboratorio;
		this.cnpjLaboratorio = cnpjLaboratorio;
		this.inscricaoEstadualLaboratorio = inscricaoEstadualLaboratorio;
		this.enderecoLaboratorio = enderecoLaboratorio;
		this.telefoneLaboratorio = telefoneLaboratorio;
	}

	private void mostraLaboratorio(){
		System.out.printf("|   Laboratório: %s|\n"+this.nomeFantasiaLaboratorio);
	}
}