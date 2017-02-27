#include <stdio.h>
#include <stdlib.h>

typedef struct{
    char Name[50];
    char Address[100];
    int Registration;
} Student;

int main(){
    int N, I;

    printf("Tamanho do vetor de estudantes\n");
    scanf("%d", &N); getchar();
    Student *P = malloc(N * sizeof(Student));

    if(!P){
        printf("Memória não alocada\n");
        return 0;
    }

    printf("Memória alocada\n");
    printf("Insira %d estudantes(Nome,Endereço e Matrícula)\n", N);

    for(I=0; I<N; I++){
        printf("Nome\n");
        fgets(P[I].Name, 50, stdin);
        printf("Endereco\n");
        fgets(P[I].Address, 50, stdin);
        printf("Matricula:\n");
        scanf("%d", &P[I].Registration); getchar();
          if (N-I-1)
            printf("Restam inserir %d estudantes\n",N-I-1);
    }

    printf("______________________________________________________\n");
    for(I = N; I > 0; I--){
        printf("Nome: %s", P[I-1].Name);
        printf("Endereço: %s", P[I-1].Address);
        printf("Matrícula: %d\n", P[I-1].Registration);
        printf("______________________________________________________\n");
    }

    return 0;
}
