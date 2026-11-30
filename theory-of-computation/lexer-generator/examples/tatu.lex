# Tatu: the tokens of the small language that the compiler of this repository digs down to RISC-V.
# Tatu has int and bool values, functions, if and else, and while loops.

let digit  = [0-9]
let letter = [A-Za-z_]

# White space and comments are dropped.
skip  SPACE          [\ \t\r\n]+
skip  LINE_COMMENT   //[^\n]*
skip  BLOCK_COMMENT  /\*([^*]|\*+[^*/])*\*+/

# Keywords come before IDENT: when two rules match the same text, the rule written first wins.
token INT      int
token BOOL     bool
token VOID     void
token IF       if
token ELSE     else
token WHILE    while
token RETURN   return
token TRUE     true
token FALSE    false

token IDENT    {letter}({letter}|{digit})*
token NUMBER   {digit}+

# Operators: the longest match makes <= one token, not < followed by =.
token EQ       ==
token NE       !=
token LE       <=
token GE       >=
token AND      &&
token OR       \|\|
token ASSIGN   =
token LT       <
token GT       >
token NOT      !
token PLUS     \+
token MINUS    -
token STAR     \*
token SLASH    /
token PERCENT  %

token LPAREN   \(
token RPAREN   \)
token LBRACE   \{
token RBRACE   }
token COMMA    ,
token SEMI     ;
