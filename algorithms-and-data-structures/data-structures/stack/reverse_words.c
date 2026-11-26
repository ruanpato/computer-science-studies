#include <stdio.h>

typedef struct {
    char Vetor[112];
    int Top;
} PilhaCaractere;

void IniPilha(PilhaCaractere *p){
    p->Top = -1;
}

void Push(PilhaCaractere *p, char c){
    p->Vetor[++p->Top] = c;
}

char Pop(PilhaCaractere *p){
    return p->Vetor[p->Top--];
}

int main(){
    char str[1123];
    PilhaCaractere p;
    int i, j;

    printf("Frase:\n");
    fgets(str, 1123, stdin);

    IniPilha(&p);
    for(i = j = 0; str[i]; i++){
        if(str[i] == ' ' || str[i] == '\n'){
            while(str[j] != ' ' && str[j] != '\n'){
                str[j++] = Pop(&p);
            }
            j++;
        } else {
            Push(&p, str[i]);
        }
    }
    printf("%s", str);

    return 0;
}
