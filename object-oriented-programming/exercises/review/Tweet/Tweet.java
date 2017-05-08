public class Tweet{
	private String autor;
	private String mensagem;
	protected int data;
	public String hash;

	public void retweet(){
		System.out.println("Autor: "+this.autor+"\nMensagem: RT "+this.mensagem+"\nData: "+this.data+"\nHash: "+this.hash); 
	}

	//Getters
	public String getAutor(){
		return autor;
	}

	public String getMensagem(){
		return mensagem;
	}

	public int getData(){
		return data;
	}

	public String getHash(){
		return hash;
	}

	//Setters
	public void setAutor(String auxAutor){
		this.autor = auxAutor;
	}

	public void setMensagem(String auxMensagem){
		this.mensagem = auxMensagem;
	}

	public void setData(int auxData){
		this.data = auxData;
	}

	public void setHash(String auxHash){
		this.hash = auxHash;
	}

}