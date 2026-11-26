//Wrong Answer 5%
var
    Name : string;
    Salary, Sales : double;
begin
    readln(Name);
    readln(Salary);
    readln(Sales);
    writeln('TOTAL = R$ ', (Salary+(Sales/100)*15):0:2);
end.
