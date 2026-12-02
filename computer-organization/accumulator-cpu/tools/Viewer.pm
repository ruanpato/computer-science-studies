# Shows the trace of a run, one line per clock cycle: as a table, or as a screen that is drawn again at each one.
package Viewer;
use strict;
use warnings;
use Isa;

my @states = qw(fetch decode read_pointer read_operand execute iterate write_word jump save_return);
my %color = (state => '1;36', register => '1;33', address => '1;32', dim => '2');

sub new {
    my ($class, $program, $option) = @_;
    my $colors = -t STDOUT && !$option->{'no-color'} && !defined $ENV{NO_COLOR};
    return bless { program => $program, option => $option, colors => $colors }, $class;
}

sub paint {
    my ($self, $kind, $text) = @_;
    return $self->{colors} ? "\e[$color{$kind}m$text\e[0m" : $text;
}

# One cycle of the trace: the registers as they are before the clock edge that ends it.
sub read_cycle {
    my ($line) = @_;
    my %cycle;
    @cycle{qw(cycle state pc ir mar mdr w address access data)} = split ' ', $line;
    $cycle{$_} = hex $cycle{$_} for qw(pc ir mar mdr w address data);
    return \%cycle;
}

sub instruction {
    my ($self, $cycle) = @_;
    return $cycle->{state} eq 'fetch' ? '' : Isa::disassemble($cycle->{ir}, $self->{program}{labels});
}

sub what_happens {
    my ($cycle) = @_;
    my ($access, $address, $data) = @$cycle{qw(access address data)};
    return '' if $access eq 'none';
    return sprintf '%4d -> %04X', $address, $data if $access eq 'read';
    return sprintf '%4d <- %04X', $address, $data;
}

sub table {
    my ($self, $path) = @_;
    open my $trace, '<', $path or die "cannot read $path: $!\n";
    my $shown = 0;
    while (my $line = <$trace>) {
        my $cycle = read_cycle($line);
        printf "%7s  %-12s %4s  %4s  %4s  %4s  %6s  %-12s  %s\n", qw(cycle state PC IR MAR MDR W memory instruction)
            unless $shown++;
        my $rest = sprintf ' %4d  %04X  %4d  %04X  %6d  %-12s  %s', @$cycle{qw(pc ir mar mdr)},
            Isa::signed_word($cycle->{w}), what_happens($cycle),
            $cycle->{state} eq 'decode' ? $self->instruction($cycle) : '';
        $rest =~ s/\s+\z//;
        print $self->paint($cycle->{state} eq 'fetch' ? 'state' : 'dim',
            sprintf '%7d  %-12s', @$cycle{qw(cycle state)}), "$rest\n";
    }
    close $trace;
    return $shown;
}

# Enter goes to the next cycle and q leaves; --delay goes on by itself. The keys come from the terminal, since
# standard input is the console of the program.
sub animate {
    my ($self, $path) = @_;
    my $delay = $self->{option}{delay};
    my $keys;
    if (!defined $delay && !open $keys, '<', '/dev/tty') {
        print STDERR "--animate needs a terminal for its keys; use --delay to go on without them.\n";
        exit 2;
    }
    my @memory = @{ $self->{program}{words} };
    my ($output, $shown) = ('', 0);
    open my $trace, '<', $path or die "cannot read $path: $!\n";
    while (my $line = <$trace>) {
        my $cycle = read_cycle($line);
        if ($cycle->{cycle} >= $self->{option}{from}) {
            $shown++;
            print "\e[H\e[2J", $self->screen($cycle, \@memory, $output);
            if (defined $delay) { select undef, undef, undef, $delay }
            else {
                print "\nEnter: next cycle   q: leave > ";
                my $key = <$keys> // 'q';
                last if $key =~ /^q/i;
            }
        }
        if ($cycle->{access} eq 'write') {
            if    ($cycle->{address} < $Isa::PROGRAM_WORDS) { $memory[ $cycle->{address} ] = $cycle->{data} }
            elsif ($cycle->{address} == $Isa::DEVICES{CONSOLE_OUT}) { $output .= chr($cycle->{data} & 0xFF) }
        }
    }
    close $trace;
    return $shown;
}

sub screen {
    my ($self, $cycle, $memory, $output) = @_;
    my $text = sprintf "%s, cycle %d\n\n  ", $self->{program}{name}, $cycle->{cycle};
    $text .= join ' ', map { $_ eq $cycle->{state} ? $self->paint(state => "[$_]") : $self->paint(dim => $_) } @states;
    $text .= "\n\n";
    my @registers = (
        [ PC => $cycle->{pc}, 'the next instruction' ],
        [ IR => $cycle->{ir}, $self->instruction($cycle) ],
        [ MAR => $cycle->{mar}, $self->{program}{labels}{ $cycle->{mar} } // '' ],
        [ MDR => $cycle->{mdr}, Isa::signed_word($cycle->{mdr}) ],
        [ W => $cycle->{w}, Isa::signed_word($cycle->{w}) ],
    );
    $text .= sprintf "  %-4s %s  %s\n", $_->[0],
        $self->paint(register => $_->[0] =~ /^(PC|MAR)\z/ ? sprintf '%4d', $_->[1] : sprintf '%04X', $_->[1]), $_->[2]
        for @registers;
    $text .= sprintf "\n  memory %s\n\n", what_happens($cycle) || 'at rest';

    # Eight words around the address of the cycle, next to eight around the last one the program pointed at.
    my @windows = map { my $first = $_ - 3; $first < 0 ? 0 : $first } $cycle->{pc}, $cycle->{mar};
    for my $row (0 .. 7) {
        my @cells = map {
            my $address = $_ + $row;
            my $cell = $address >= $Isa::MEMORY_WORDS ? '' : sprintf '%4d %-16.16s %04X', $address,
                $self->{program}{labels}{$address} // '', $memory->[$address] // 0;
            $address == $cycle->{address} && $cycle->{access} ne 'none' ? $self->paint(address => $cell) : $cell;
        } @windows;
        $text .= "  $cells[0]      $cells[1]\n";
    }
    my @lines = split /\n/, $output;
    @lines = @lines[ -6 .. -1 ] if @lines > 6;
    $text .= "\n  console\n" . join '', map { "  | $_\n" } @lines;
    return $text;
}

1;
