#include <stdio.h>
#include <stdlib.h>

int main(void){
    int N, I;

    printf("Tamanho do vetor\n");
    scanf("%d", &N);
    int *P = malloc(N * sizeof(int));

    if(!P){
        printf("A memórIa não pode ser alocada.\n");
        return 0;
    }

    printf("Memória alocada\n");
    printf("Insira %d, números inteiros\n", N);

    for(I = 0; I < N; I++){
        scanf("%d", P + I);
    }

    for(I = N; I > 0; I--){
        printf("%d ", P[I-1]);
    }
    printf("\n");

    return 0;
}
