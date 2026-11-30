# A specification with one mistake on each rule.
let digit = [0-9]
token number {digit}+
token WORD   [a-z]+ [A-Z]+
token SIGN   [+-
token NUM    {digits}+
tokn  DOT    \.
