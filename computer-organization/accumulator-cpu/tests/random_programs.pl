#!/usr/bin/env perl
# Writes programs of random instructions, to run on the VHDL computer and on the model. They only jump forward, so
# they all end: at a HALT, or before it, at a division by zero or at a word that is not an instruction. The
# same seed writes the same programs.
#
#   perl tests/random_programs.pl <how many> <seed> <folder>
use strict;
use warnings;

my ($how_many, $state, $folder) = @ARGV;

# A linear congruential generator, so that the programs do not depend on the version of Perl.
sub random {
    my ($limit) = @_;
    $state = ($state * 1103515245 + 12345) % 2**31;
    return int($state / 2**31 * $limit);
}

# Small numbers, large ones and the ends of the range.
sub number {
    my $kind = random(4);
    return random(21) - 10        if $kind < 2;
    return random(65536) - 32768  if $kind == 2;
    return (0, 1, -1, 32767, -32768, 255)[ random(6) ];
}

my ($length, $cells) = (150, 24);
for my $index (1 .. $how_many) {
    open my $file, '>', sprintf('%s/random_%02d.asm', $folder, $index) or die "cannot write in $folder: $!\n";
    print {$file} "; Random program $index.\n";
    for my $line (0 .. $length - 1) {
        my $cell    = 'cell' . random($cells);
        my $operand = random(3) ? $cell : "(to_$cell)";
        my $forward = 'line' . ($line + 1 + random(6));
        my $kind    = random(100);
        my $text =
              $kind < 12 ? 'LOAD ' . (random(2) ? $operand : '#' . (random(1024) - 512))
            : $kind < 30 ? "STORE $operand"
            : $kind < 70 ? (qw(ADD SUB MUL AND OR XOR ADD SUB MUL))[ random(9) ] . ' '
                . (random(3) ? $operand : '#' . (random(1024) - 512))
            : $kind < 78 ? (qw(DIV REM))[ random(2) ] . ' ' . (random(4) ? '#' . (1 + random(300)) : $operand)
            : $kind < 92 ? (qw(JUMP JZERO JNEG))[ random(3) ] . ' ' . $forward
            : $kind < 95 ? 'LOAD RANDOM'
            : $kind < 97 ? 'STORE CONSOLE_OUT'
            : $kind < 99 ? "CALL line" . ($line + 2)
            : random(4)  ? 'XOR #-1'
            :              '.word ' . (0x8C00 + random(0x400));
        print {$file} "line$line: $text\n";
    }
    print {$file} "line$_: HALT\n" for $length .. $length + 8;
    print {$file} "cell$_: .word " . number() . "\n" for 0 .. $cells - 1;
    print {$file} "to_cell$_: .word cell" . random($cells) . "\n" for 0 .. $cells - 1;
    close $file;
}
