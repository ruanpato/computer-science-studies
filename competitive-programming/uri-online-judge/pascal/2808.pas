
Type 
    Square =   array[0..2] Of char;

Var 
    Start, Finish :   Square;
    Flag, i0, i1, j0, j1 :   integer;
Begin
    readln(Start, Finish);
    Flag := 0;
    i0 := ord(Start[0]);
    i1 := (ord(Start[1]));
    j0 := (ord(Finish[0]));
    j1 := (ord(Finish[1]));
    If ( (((i0+2 = j0) Or (i0-2 = j0)) And ((i1+1 = j1) Or (i1-1 = j1))) Or (((i1+2 = j1) Or (i1-2 = j1)) And
       ((i0+1 = j0)
       Or (i0-1 = j0))) ) Then
        Begin
            writeln('VALIDO');
        End
    Else
        Begin
            writeln('INVALIDO');
        End;
End.
