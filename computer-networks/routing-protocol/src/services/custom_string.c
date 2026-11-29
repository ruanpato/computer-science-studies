#include "../headers/custom_string.h"
#include <stdio.h>

void print_test(char content[]) {
    printf("%s%s%s%s%s\n", ANSI_BACKGROUND_WHITE, ANSI_FOREGROUND_RED, ANSI_EFFECT_UNDERLINE, content,
           ANSI_EFFECT_RESET);
}
