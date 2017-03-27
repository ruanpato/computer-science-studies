import java.util.Scanner;
public class Teste1{
  public static void main(String[] Args){
      Scanner SC = new Scanner(System.in);
      int Qnt = SC.nextInt();
      while(Qnt>0){
        int Identi=Qnt;
        int Num = SC.nextInt();
        System.out.println("Number "+(Qnt-Identi)+": Equals: "+Num);
        Qnt--;
      }
  }
}
