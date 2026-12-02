#!/usr/bin/env perl
# The command line of the accumulator computer: assembles programs, runs them on the VHDL computer simulated by
# GHDL, shows a run cycle by cycle, counts cycles, and compares the VHDL computer with the model in Emulator.pm.
use strict;
use warnings;
use Cwd qw(abs_path);
use File::Basename qw(dirname basename);
use lib dirname(abs_path($0));
use Isa;
use Assembler;
use Emulator;
use Viewer;

my $root = dirname(dirname(abs_path($0)));
my $cpu  = 'computer-organization/accumulator-cpu';
$| = 1;

my %commands = (
    programs => \&list_programs,
    run      => \&run_program,
    step     => \&step_program,
    count    => \&count_program,
    list     => \&list_words,
    emulate  => \&emulate_program,
    check    => \&check_program,
);

my $usage = <<"TEXT";
Usage: ./run $cpu run <command> [program] [options]

  programs            the sample programs
  run PROGRAM         runs it on the VHDL computer; what you type goes to its console
  step PROGRAM        runs it and shows the registers cycle by cycle
  count PROGRAM       runs it and shows how many cycles each kind of instruction took
  list PROGRAM        the words the assembler makes of it
  emulate PROGRAM     runs it on the model that the tests compare the VHDL computer with
  check PROGRAM       runs it on both and compares output, registers, memory and cycles

A program is a name of the first command or the path of an .asm file.

  --from N            step: the first cycle to show (default 0)
  --cycles N          step: how many cycles to show (default 40)
  --animate           step: redraws the screen; Enter goes on, q leaves
  --delay SECONDS     step --animate: goes on by itself
  --limit N           stops the program after N cycles (default 20000000)
  --expect A=1,B=2    check: the words these labels must have at the end; W is the accumulator
  --no-color          no colours; the NO_COLOR variable does the same
TEXT

my @words;
my %option = (from => 0, cycles => 40, limit => 20_000_000);
while (@ARGV) {
    my $argument = shift @ARGV;
    if    ($argument =~ /^(-h|--help)\z/)        { print $usage; exit 0 }
    elsif ($argument =~ /^--(animate|no-color)\z/) { $option{$1} = 1 }
    elsif ($argument =~ /^--(from|cycles|limit|delay)\z/) {
        my ($name, $value) = ($1, shift @ARGV);
        my $shape = $name eq 'delay' ? qr/^\d+(\.\d+)?\z/ : qr/^\d{1,9}\z/;
        refuse("--$name needs a number") unless defined $value && $value =~ $shape;
        refuse("--$name must be at least 1") if $name =~ /cycles|limit/ && $value < 1;
        $option{$name} = $value;
    }
    elsif ($argument eq '--expect') {
        $option{expect} = shift @ARGV // '';
        refuse('--expect needs values such as W=5050,total=5050')
            unless $option{expect} =~ /^\w+=-?\d{1,5}(,\w+=-?\d{1,5})*\z/;
    }
    elsif ($argument =~ /^--/) { refuse("There is no option '$argument'") }
    else                       { push @words, $argument }
}
if (!@words) { print $usage; exit 0 }

sub refuse {
    my ($message) = @_;
    print STDERR "$message\nRun it without arguments to see what it accepts.\n";
    exit 2;
}

# The comment at the top of a program, up to its first full stop, as one line.
sub describe {
    my ($path) = @_;
    open my $source, '<', $path or return '';
    my $text = '';
    while (my $line = <$source>) {
        last unless $line =~ /^;\s*(.*?)\s*\z/;
        $text .= ($text eq '' ? '' : ' ') . $1;
    }
    close $source;
    $text =~ s/[.:](\s.*)?\z//s;
    $text =~ s/[.:]\s.*//s;
    return $text;
}

sub list_programs {
    for my $path (sort glob 'programs/*.asm') {
        my $name = basename($path, '.asm');
        next if $name eq 'lib';
        printf "%-12s %s\n", $name, describe($path);
    }
    return 0;
}

sub assembled {
    my ($name) = @_;
    my $path = $name =~ /\.asm\z/ ? $name : "programs/$name.asm";
    if (!-f $path) {
        print STDERR "There is no program '$name'.\nThe command 'programs' lists the ones there are.\n";
        exit 2;
    }
    my $program = Assembler::assemble($path);
    if (@{ $program->{errors} }) {
        print STDERR "$_\n" for @{ $program->{errors} };
        exit 1;
    }
    $program->{name} = basename($path, '.asm');
    return $program;
}

# Simulates the VHDL computer. Returns what the runner measured; its output goes to standard output, or to a
# file when one is given.
sub simulate {
    my ($program, $output, @generics) = @_;
    my $base  = "build/$program->{name}";
    my $image = "$base.hex";
    open my $file, '>', $image or die "cannot write $image: $!\n";
    printf {$file} "%04X\n", $_ for @{ $program->{words} };
    close $file;
    unlink "$base.final";

    my $console;
    if ($output) {
        open $console, '>&', \*STDOUT or die "cannot copy the output: $!\n";
        open STDOUT, '>', $output or die "cannot write $output: $!\n";
    }
    my $status = system 'ghdl', '--elab-run', '--std=08', '--workdir=build/work', 'runner',
        "-gimage=$image", "-gfinal=$base.final", "-gmax_cycles=$option{limit}", @generics,
        '--ieee-asserts=disable-at-0';
    if ($output) { open STDOUT, '>&', $console or die "cannot restore the output: $!\n" }
    if ($status != 0 || !-f "$base.final") { print STDERR "The simulation failed.\n"; exit 1 }
    return read_final("$base.final");
}

sub read_final {
    my ($path) = @_;
    my %final = (words => [], kinds => {});
    open my $file, '<', $path or die "cannot read $path: $!\n";
    while (my $line = <$file>) {
        my ($what, @fields) = split ' ', $line;
        if    ($what eq 'word') { $final{words}[ $fields[0] ] = hex $fields[1] }
        elsif ($what eq 'kind') { $final{kinds}{"$fields[0] $fields[1]"} = [ @fields[ 2 .. 5 ] ] }
        elsif ($what =~ /^(pc|w)\z/) { $final{$what} = hex $fields[0] }
        else                         { $final{$what} = $fields[0] }
    }
    close $file;
    return \%final;
}

my %stops = (
    halt    => 'Halted',
    illegal => 'Stopped at an illegal instruction',
    divide  => 'Stopped at a division by zero',
    limit   => 'Stopped by --limit',
);

sub report {
    my ($program, $final) = @_;
    my $last = ($final->{pc} - 1) % $Isa::MEMORY_WORDS;
    my $where = $final->{stop} eq 'limit' ? '' : sprintf ' at address %d (%s)', $last, place($program, $last);
    return sprintf "%s%s after %d instructions in %d cycles, with W = %d.\n", $stops{ $final->{stop} }, $where,
        $final->{instructions}, $final->{cycles}, Isa::signed_word($final->{w});
}

# An address as the label before it and the distance to it.
sub place {
    my ($program, $address) = @_;
    for (my $at = $address; $at >= 0; $at--) {
        my $label = $program->{labels}{$at} // next;
        return $at == $address ? $label : $label . '+' . ($address - $at);
    }
    return $address;
}

sub status { return $_[0]{stop} eq 'halt' ? 0 : 1 }

sub run_program {
    my $program = assembled(@_);
    my $final   = simulate($program, undef);
    print STDERR report($program, $final);
    return status($final);
}

sub step_program {
    my $program = assembled(@_);
    my $trace   = "build/$program->{name}.trace";
    my $final   = simulate($program, "build/$program->{name}.out", "-gtrace=$trace",
        "-gtrace_from=" . ($option{animate} ? 0 : $option{from}), "-gtrace_cycles=" . ($option{animate}
        ? $option{from} + $option{cycles} : $option{cycles}));
    my $view = Viewer->new($program, \%option);
    my $shown = $option{animate} ? $view->animate($trace) : $view->table($trace);
    print "\n", $shown ? '' : "The program ended before cycle $option{from}.\n", report($program, $final);
    return status($final);
}

sub count_program {
    my $program = assembled(@_);
    my $final   = simulate($program, "build/$program->{name}.out");
    printf "%-12s %-10s %9s  %-8s %10s  %7s\n", 'instruction', 'mode', 'times', 'cycles', 'total', 'share';
    for my $kind (sort { by_code($a, $b) } keys %{ $final->{kinds} }) {
        my ($opcode, $mode) = split ' ', $kind;
        my ($times, $least, $most, $total) = @{ $final->{kinds}{$kind} };
        my $name = $Isa::NAMES[$opcode] // 'illegal';
        printf "%-12s %-10s %9d  %-8s %10d  %5.1f %%\n", $name, $name eq 'HALT' ? '' : $Isa::MODE_NAMES[$mode] // '',
            $times, $least == $most ? $least : "$least or $most", $total, 100 * $total / $final->{cycles};
    }
    printf "%-12s %-10s %9d  %-8.2f %10d\n", 'all', '', $final->{instructions},
        $final->{cycles} / $final->{instructions}, $final->{cycles};
    print "\n", report($program, $final);
    return status($final);
}

sub by_code {
    my @codes = map { [split] } @_;
    return $codes[0][0] <=> $codes[1][0] || $codes[0][1] <=> $codes[1][1];
}

sub list_words {
    my $program = assembled(@_);
    my $file = '';
    for my $line (@{ $program->{lines} }) {
        my ($address, $words, $path, $number, $text) = @$line;
        if ($path ne $file) { $file = $path; print "; $path\n" }
        if (!@$words) { printf "%-12s%s\n", '', $text; next }
        printf "%4d  %04X  %s\n", $address, $words->[0], $text;
        printf "%4d  %04X\n", $address + $_, $words->[$_] for 1 .. $#$words;
    }
    return 0;
}

sub read_input {
    local $/;
    return scalar <STDIN> // '';
}

sub emulate_program {
    my $program = assembled(@_);
    my $final   = Emulator::run($program->{words}, read_input(), $option{limit});
    print $final->{output};
    print STDERR report($program, $final);
    return status($final);
}

# Both computers get the same input, and everything they leave behind has to be the same.
sub check_program {
    my $program = assembled(@_);
    my $input   = read_input();
    my $base    = "build/$program->{name}";
    open my $file, '>', "$base.in" or die "cannot write $base.in: $!\n";
    print {$file} $input;
    close $file;
    open STDIN, '<', "$base.in" or die "cannot read $base.in: $!\n";
    my $vhdl = simulate($program, "$base.out");
    open $file, '<', "$base.out" or die "cannot read $base.out: $!\n";
    $vhdl->{output} = do { local $/; <$file> // '' };
    close $file;
    my $model = Emulator::run($program->{words}, $input, $option{limit});

    my @differences;
    for my $what (qw(stop instructions cycles pc w output)) {
        push @differences, "$what: the VHDL computer has '$vhdl->{$what}' and the model has '$model->{$what}'"
            if $vhdl->{$what} ne $model->{$what};
    }
    for my $address (0 .. $Isa::MEMORY_WORDS - 1) {
        my ($word, $expected) = ($vhdl->{words}[$address], $model->{words}[$address]);
        push @differences, sprintf 'word %d (%s): the VHDL computer has %04X and the model has %04X', $address,
            place($program, $address), $word, $expected
            if $word != $expected;
    }
    for my $kind (sort keys %{ { %{ $vhdl->{kinds} }, %{ $model->{kinds} } } }) {
        my ($measured, $expected) = map { join ' ', @{ $_->{kinds}{$kind} // ['none'] } } $vhdl, $model;
        push @differences, "cycles of opcode and mode $kind: measured $measured, expected $expected"
            if $measured ne $expected;
    }
    for my $pair (split /,/, $option{expect} // '') {
        my ($name, $expected) = split /=/, $pair;
        my $address = $program->{names}{$name};
        my $word = $name eq 'W' ? $vhdl->{w} : defined $address ? $vhdl->{words}[$address] : undef;
        my $value = defined $word ? Isa::signed_word($word) : 'not defined';
        push @differences, "$name should be $expected and is $value" if $value ne $expected;
    }
    if (@differences) {
        splice @differences, 10, @differences - 10, '... and more' if @differences > 11;
        print "$_\n" for "$program->{name}: something differs", @differences;
        return 1;
    }
    print "$program->{name}: the VHDL computer and the model agree. ", report($program, $vhdl);
    return 0;
}

my $command = shift @words;
my $action  = $commands{$command} or refuse("There is no command '$command'");
refuse("'$command' takes " . ($command eq 'programs' ? 'no program' : 'one program'))
    unless @words == ($command eq 'programs' ? 0 : 1);
chdir $root or die "cannot enter $root: $!
";
mkdir 'build' unless -d 'build';
exit $action->(@words);
