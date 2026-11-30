# A first draft of the Tatu keywords, with the rules in the wrong order.

let letter = [a-z]
let digit  = [0-9]

skip  SPACE   [\ \n]+
token IDENT   {letter}+
token IF      if
token WHILE   while
token NUMBER  [0-9]+
