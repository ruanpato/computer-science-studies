# Orders at Café Quântico, where every espresso is hot and cold until somebody sips it.

let digit = [0-9]

skip  SPACE   [\ \t\r\n]+
skip  NOTE    \([^)]*\)

token DRINK   espresso|cappuccino|latte|mocha
token SIZE    small|large|superposed
token TIMES   x
token COUNT   {digit}+
token PRICE   R\${digit}+,{digit}{digit}
token WORD    [a-z]+
token COMMA   ,
token END     \.
