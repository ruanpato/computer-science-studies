var
    Number, Hours : integer;
    HourlyRate : double;
begin
    readln(Number);
    readln(Hours);
    readln(HourlyRate);
    writeln('NUMBER = ', Number); 
    writeln('SALARY = U$ ', (Hours*HourlyRate):0:2);
end.
