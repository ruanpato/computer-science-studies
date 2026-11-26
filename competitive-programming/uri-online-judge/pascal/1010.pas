
Var 
    Code0, Code1, Quantity0, Quantity1 :   integer;
    Price0, Price1 :   double;
Begin
    readln(Code0, Quantity0, Price0);
    readln(Code1, Quantity1, Price1);
    writeln('VALOR A PAGAR: R$ ', (Quantity0*Price0+Quantity1*Price1):   0:   2);
End.
