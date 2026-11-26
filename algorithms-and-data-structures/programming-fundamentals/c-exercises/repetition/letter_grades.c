#include <stdio.h>

int main(void){
	double N1=0.0,N2=0.0,N3=0.0; int Qnt=75; long long int Cod;
	while(Qnt--){
		scanf("%lld %lf %lf %lf",&Cod,&N1,&N2,&N3); 
		if((N1+N2+N3)/3>=0.0&&(N1+N2+N3)/3<=4.9)printf("|Matricula: %lld|\n|Conceito : D|\n",Cod);
		else if((N1+N2+N3)/3>=5.0&&(N1+N2+N3)/3<=6.9)printf("|Matricula: %lld|\n|Conceito : C|\n",Cod);
		else if((N1+N2+N3)/3>=7.0&&(N1+N2+N3)/3<=8.9)printf("|Matricula: %lld|\n|Conceito : B|\n",Cod);
		else if((N1+N2+N3)/3>=9.0&&(N1+N2+N3)/3<=10.0)printf("|Matricula: %lld|\n|Conceito : A|\n",Cod);
	}	
	return 0;
}
