# A model of the computer, one instruction at a time, written without looking at registers or states: the
# reference the VHDL computer is compared with. It also says how many cycles the VHDL one takes, from the table
# of Isa.pm, since the random source of the computer moves with the clock.
package Emulator;
use strict;
use warnings;
use Isa;

# Runs an image with a text as its input. Returns what the runner writes at the end: stop, cycles,
# instructions, pc, w, words and kinds, and the output.
sub run {
    my ($words, $input, $max_cycles) = @_;
    $max_cycles //= 20_000_000;
    my @memory = (@$words, (0) x ($Isa::MEMORY_WORDS - @$words));
    $input =~ s/\r//g;
    $input .= "\n" if $input ne '' && $input !~ /\n\z/;
    my $typed  = 0;
    my $output = '';
    my ($pc, $w, $cycles, $instructions, $stop) = (0, 0, 0, 0, undef);
    my ($shift, $clock) = (0, 0);    # the random source, and the cycle it has reached
    my %kinds;

    # The clock edges that a word is read after: the fetch, or the cycle of the pointer or of the operand.
    my $read = sub {
        my ($address, $edges) = @_;
        return $memory[$address] if $address < $Isa::PROGRAM_WORDS;
        if ($address == $Isa::DEVICES{CONSOLE_IN}) {
            return $typed < length $input ? ord substr $input, $typed++, 1 : 0xFFFF;
        }
        if ($address == $Isa::DEVICES{RANDOM}) {
            while ($clock < $edges) {
                my $bit = 1 ^ ($shift ^ $shift >> 2 ^ $shift >> 3 ^ $shift >> 5) & 1;
                $shift = $shift >> 1 | $bit << 15;
                $clock++;
            }
            return $shift & 0x7FFF;
        }
        return 0;
    };
    my $write = sub {
        my ($address, $word) = @_;
        if    ($address < $Isa::PROGRAM_WORDS)          { $memory[$address] = $word }
        elsif ($address == $Isa::DEVICES{CONSOLE_OUT})  { $output .= chr($word & 0xFF) }
        return;
    };

    until ($stop) {
        if ($cycles >= $max_cycles) { $stop = 'limit'; last }
        my $word = $read->($pc, $cycles);
        $pc = ($pc + 1) % $Isa::MEMORY_WORDS;
        $instructions++;
        my $spent;
        if (!Isa::is_legal($word)) {
            ($stop, $spent) = ('illegal', 2);
        }
        else {
            my ($name, $mode, $operand) = ($Isa::NAMES[ $word >> 12 ], $word >> 10 & 3, $word & 0x3FF);
            $spent = Isa::cycles($name, $mode);
            if ($name eq 'HALT') { $stop = 'halt' }
            elsif ($name eq 'JZERO' && $w != 0 || $name eq 'JNEG' && $w < 0x8000) {
                $spent = $Isa::CYCLES_NOT_TAKEN;
            }
            else {
                my $address = $operand;
                $address = $read->($operand, $cycles + 2) & 0x3FF if $mode == $Isa::INDIRECT;
                if    ($name eq 'STORE')        { $write->($address, $w) }
                elsif ($name =~ /^J/)           { $pc = $address }
                elsif ($name eq 'CALL') {
                    $write->($address, $pc);
                    $pc = ($address + 1) % $Isa::MEMORY_WORDS;
                }
                else {
                    my $value =
                          $mode == $Isa::IMMEDIATE ? Isa::immediate($operand)
                        : $read->($address, $cycles + ($mode == $Isa::INDIRECT ? 3 : 2));
                    my $result = calculate($name, $w, $value);
                    if   (defined $result) { $w = $result }
                    else                   { $stop = 'divide'; $spent -= 17 }
                }
            }
        }
        $cycles += $spent;
        my $kind = ($word >> 12) . ' ' . ($word >> 10 & 3);
        $kinds{$kind} //= [ 0, $spent, $spent, 0 ];
        $kinds{$kind}[0]++;
        $kinds{$kind}[1] = $spent if $spent < $kinds{$kind}[1];
        $kinds{$kind}[2] = $spent if $spent > $kinds{$kind}[2];
        $kinds{$kind}[3] += $spent;
    }
    return {
        stop => $stop, cycles => $cycles, instructions => $instructions, pc => $pc, w => $w,
        words => \@memory, kinds => \%kinds, output => $output,
    };
}

# The new accumulator, or undef for a division by zero.
sub calculate {
    my ($name, $w, $value) = @_;
    return $value                  if $name eq 'LOAD';
    return ($w + $value) & 0xFFFF  if $name eq 'ADD';
    return ($w - $value) & 0xFFFF  if $name eq 'SUB';
    return $w & $value             if $name eq 'AND';
    return $w | $value             if $name eq 'OR';
    return $w ^ $value             if $name eq 'XOR';
    my ($x, $y) = (Isa::signed_word($w), Isa::signed_word($value));
    return ($x * $y) & 0xFFFF if $name eq 'MUL';
    return if $y == 0;
    my $quotient = int($x / $y);    # towards zero
    return ($name eq 'DIV' ? $quotient : $x - $quotient * $y) & 0xFFFF;
}

1;
