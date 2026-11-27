import java.util.*;

class Publisher{
	private int publisherCode;
	private String name;
	private String cnpj;

	Scanner in = new Scanner(System.in);

	public Publisher(int publisherCode, String name, String cnpj){
		setPublisherCode(publisherCode);
		setName(name);
		setCNPJ(cnpj);
	}

	public void setPublisherCode(int publisherCode){
		this.publisherCode = publisherCode;
	}

	public void setName(String name){
		this.name = name;
	}

	public void setCNPJ(String cnpj){
		this.cnpj = cnpj;
	}

	public int getPublisherCode(){
		return this.publisherCode;
	}

	public String getName(){
		return this.name;
	}

	public String getCNPJ(){
		return this.cnpj;
	}
	
}