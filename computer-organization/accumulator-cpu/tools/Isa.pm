# The instruction set: names, encoding, and the cycles each instruction takes. The README and the VHDL package
# cpu_types say the same; the tests compare them by running programs on both.
package Isa;
use strict;
use warnings;

our $MEMORY_WORDS   = 1024;
our $PROGRAM_WORDS  = 1008;    # the last 16 addresses are devices
our %DEVICES        = (CONSOLE_OUT => 1008, CONSOLE_IN => 1009, RANDOM => 1010);
our @NAMES          = qw(HALT LOAD STORE ADD SUB MUL DIV REM AND OR XOR JUMP JZERO JNEG CALL);
our %OPCODE         = map { $NAMES[$_] => $_ } 0 .. $#NAMES;
our ($IMMEDIATE, $DIRECT, $INDIRECT) = (0, 1, 2);
our @MODE_NAMES     = qw(immediate direct indirect);

my %needs_address = map { $_ => 1 } qw(STORE JUMP JZERO JNEG CALL);
my %iterates      = map { $_ => 1 } qw(MUL DIV REM);

sub needs_address { return $needs_address{ $_[0] } }

# Cycles of an instruction that is not a jump that stays: fetch and decode, the pointer, and what is left.
sub cycles {
    my ($name, $mode) = @_;
    return 2 if $name eq 'HALT';
    my $cycles = $needs_address{$name} ? 3 : $mode == $IMMEDIATE ? 3 : 4;
    $cycles += 1  if $mode == $INDIRECT;
    $cycles += 17 if $iterates{$name};
    return $cycles;
}
our $CYCLES_NOT_TAKEN = 2;

sub signed_word { my ($word) = @_; return $word >= 0x8000 ? $word - 0x10000 : $word }

# The number an immediate operand stands for, as 16 bits: ten bits with the sign extended.
sub immediate { my ($operand) = @_; return $operand & 0x200 ? $operand | 0xFC00 : $operand }

sub is_legal {
    my ($word) = @_;
    my ($opcode, $mode) = ($word >> 12, $word >> 10 & 3);
    return 1 if $opcode == 0;
    return 0 if $opcode > $#NAMES || $mode == 3;
    return !($mode == $IMMEDIATE && $needs_address{ $NAMES[$opcode] });
}

# The instruction as it would be written. names maps addresses to labels, and may be empty.
sub disassemble {
    my ($word, $names) = @_;
    return sprintf '.word 0x%04X', $word unless is_legal($word);
    my ($name, $mode, $operand) = ($NAMES[ $word >> 12 ], $word >> 10 & 3, $word & 0x3FF);
    return $word ? sprintf('.word 0x%04X', $word) : 'HALT' if $name eq 'HALT';
    return "$name #" . signed_word(immediate($operand)) if $mode == $IMMEDIATE;
    my $place = $names->{$operand} // $operand;
    return $mode == $DIRECT ? "$name $place" : "$name ($place)";
}

1;
