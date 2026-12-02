# A two-pass assembler: the first pass gives an address to every label, the second writes the words.
package Assembler;
use strict;
use warnings;
use File::Basename qw(dirname);
use Isa;

# Assembles a file. Returns { words, names, labels, lines, errors }: the memory image, the value of each name,
# the label of each address, [address, words, file, line, text] for the listing, and the messages.
sub assemble {
    my ($path) = @_;
    my $self = {
        values => {%Isa::DEVICES},
        labels => { reverse %Isa::DEVICES },
        errors => [],
        items  => [],
        address => 0,
        included => {},
    };
    read_source($self, $path, undef);
    my (@words, @lines);
    for my $item (@{ $self->{items} }) {
        my @encoded = $item->{encode} ? $item->{encode}->() : ();
        $words[ $item->{address} + $_ ] = $encoded[$_] for 0 .. $#encoded;
        push @lines, [ $item->{address}, \@encoded, $item->{file}, $item->{line}, $item->{text} ];
    }
    if ($self->{address} > $Isa::PROGRAM_WORDS) {
        complain($self, { file => $path, line => 0 },
            "the program takes $self->{address} words, and there is room for $Isa::PROGRAM_WORDS");
    }
    my @errors = sort { $self->{included}{ $a->[0] } <=> $self->{included}{ $b->[0] } || $a->[1] <=> $b->[1] }
        @{ $self->{errors} };
    return {
        words  => [ map { $_ // 0 } @words ],
        names  => $self->{values},
        labels => $self->{labels},
        lines  => \@lines,
        errors => [ map { $_->[0] . ($_->[1] ? ":$_->[1]" : '') . ": $_->[2]" } @errors ],
    };
}

sub complain {
    my ($self, $place, $message) = @_;
    push @{ $self->{errors} }, [ $place->{file}, $place->{line}, $message ];
    return;
}

sub read_source {
    my ($self, $path, $from) = @_;
    return if $self->{included}{$path};
    $self->{included}{$path} = 1 + keys %{ $self->{included} };
    open my $source, '<', $path or do {
        my $message = "cannot read $path";
        if ($from) { complain($self, $from, $message) }
        else       { complain($self, { file => $path, line => 0 }, $message) }
        return;
    };
    my $line = 0;
    while (my $text = <$source>) {
        $line++;
        $text =~ s/\s+\z//;
        read_line($self, { file => $path, line => $line, text => $text });
    }
    close $source;
    return;
}

sub read_line {
    my ($self, $place) = @_;
    my $rest = $place->{text};

    # A semicolon starts a comment, except inside a string or a character.
    $rest =~ s/^((?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])'|[^;"'])*);.*\z/$1/;
    $rest =~ s/^\s+|\s+\z//g;

    my %item = (%$place, address => $self->{address});
    push @{ $self->{items} }, \%item;

    if ($rest =~ s/^([A-Za-z_]\w*)\s*:\s*//) {
        define($self, $place, $1, $self->{address});
        $self->{labels}{ $self->{address} } //= $1;
    }
    return if $rest eq '';

    my ($word, $operands) = $rest =~ /^(\S+)\s*(.*)\z/;
    if ($word =~ /^\./) { read_directive($self, \%item, lc $word, $operands) }
    else                { read_instruction($self, \%item, uc $word, $operands) }
    return;
}

sub define {
    my ($self, $place, $name, $value) = @_;
    if (exists $Isa::OPCODE{ uc $name }) {
        return complain($self, $place, "'$name' is an instruction and cannot be a name");
    }
    if (exists $self->{values}{$name}) {
        return complain($self, $place, "the name '$name' is already taken");
    }
    $self->{values}{$name} = $value;
    return;
}

my %escapes = (n => "\n", '\\' => '\\', '"' => '"', "'" => "'", 0 => "\0");

sub unescape {
    my ($text) = @_;
    $text =~ s/\\(.)/$escapes{$1} \/\/ "\\$1"/gse;
    return $text;
}

# The values between commas. A comma may also be a character: ','.
sub split_values {
    my ($text) = @_;
    my @values = ('');
    while ($text =~ /\G('(?:\\.|[^'\\])'|.)/gs) {
        if   ($1 eq ',') { push @values, '' }
        else             { $values[-1] .= $1 }
    }
    s/^\s+|\s+\z//g for @values;
    return @values;
}

sub read_directive {
    my ($self, $item, $directive, $operands) = @_;
    if ($directive eq '.word') {
        my @expressions = split_values($operands);
        $self->{address} += @expressions;
        $item->{encode} = sub {
            map { within($self, $item, scalar value($self, $item, $_), -32768, 65535) & 0xFFFF } @expressions;
        };
    }
    elsif ($directive eq '.string') {
        my ($text) = $operands =~ /^"((?:\\.|[^"\\])*)"\z/
            or return complain($self, $item, '.string needs a text between double quotes');
        my @characters = (map({ ord } split //, unescape($text)), 0);
        $self->{address} += @characters;
        $item->{encode} = sub { @characters };
    }
    elsif ($directive eq '.space') {
        my $count = value($self, $item, $operands);
        return unless defined $count;
        return complain($self, $item, '.space needs a number of words from 1 to 1008')
            if $count < 1 || $count > $Isa::PROGRAM_WORDS;
        $self->{address} += $count;
        $item->{encode} = sub { (0) x $count };
    }
    elsif ($directive eq '.equ') {
        my ($name, $expression) = $operands =~ /^([A-Za-z_]\w*)\s+(.+)\z/
            or return complain($self, $item, '.equ needs a name and a value, such as: .equ SNACKS 4');
        my $value = value($self, $item, $expression);
        define($self, $item, $name, $value) if defined $value;
    }
    elsif ($directive eq '.include') {
        my ($file) = $operands =~ /^"([^"]+)"\z/
            or return complain($self, $item, '.include needs a file name between double quotes');
        read_source($self, dirname($item->{file}) . "/$file", $item);
    }
    else {
        complain($self, $item, "unknown directive '$directive': use .word, .string, .space, .equ or .include");
    }
    return;
}

sub read_instruction {
    my ($self, $item, $name, $operand) = @_;
    my $opcode = $Isa::OPCODE{$name};
    if (!defined $opcode) {
        return complain($self, $item, "unknown instruction '$name': the instructions are @Isa::NAMES");
    }
    $self->{address}++;
    $item->{encode} = sub {
        if ($name eq 'HALT') {
            complain($self, $item, 'HALT takes no operand') if $operand ne '';
            return 0;
        }
        if ($operand eq '') {
            complain($self, $item, "$name needs an operand: #number, address or (address)");
            return 0;
        }
        my ($mode, $number);
        if ($operand =~ /^#\s*(.+)\z/) {
            if (Isa::needs_address($name)) {
                complain($self, $item, "$name needs an address, and #$1 is a number");
                return 0;
            }
            $mode   = $Isa::IMMEDIATE;
            $number = value($self, $item, $1);
            if (defined $number && ($number < -512 || $number > 511)) {
                complain($self, $item,
                    "$number does not fit in an instruction, which holds -512 to 511: put it in a .word and use its name");
                return 0;
            }
        }
        else {
            $mode = $Isa::DIRECT;
            if ($operand =~ /^\(\s*(.+?)\s*\)\z/) { $mode = $Isa::INDIRECT; $operand = $1 }
            $number = within($self, $item, scalar value($self, $item, $operand), 0, $Isa::MEMORY_WORDS - 1);
        }
        return $opcode << 12 | $mode << 10 | ($number // 0) & 0x3FF;
    };
    return;
}

sub within {
    my ($self, $item, $number, $least, $most) = @_;
    return 0 unless defined $number;
    return $number if $number >= $least && $number <= $most;
    complain($self, $item, "$number is out of range: it must be from $least to $most");
    return 0;
}

# The value of a sum such as map+10-1, of numbers, characters and names. undef, with a message, when it has none.
sub value {
    my ($self, $item, $expression) = @_;
    if ($expression eq '') {
        complain($self, $item, 'a value is missing');
        return;
    }
    my ($rest, $total, $sign) = ($expression, 0, 1);
    $rest =~ s/^\s+//;
    if ($rest =~ s/^([+-])\s*//) { $sign = -1 if $1 eq '-' }
    while (1) {
        my $term;
        if    ($rest =~ s/^0x([0-9A-Fa-f]+)\b//)    { $term = hex $1 }
        elsif ($rest =~ s/^(\d+)\b//)               { $term = $1 }
        elsif ($rest =~ s/^'(\\.|[^'\\])'//)        { $term = ord unescape($1) }
        elsif ($rest =~ s/^([A-Za-z_]\w*)//) {
            $term = $self->{values}{$1};
            if (!defined $term) {
                complain($self, $item, "the name '$1' is not defined");
                return;
            }
        }
        else {
            complain($self, $item, "'$expression' is not a number, a character, a name or a sum of them");
            return;
        }
        $total += $sign * $term;
        $rest =~ s/^\s+//;
        return $total if $rest eq '';
        if ($rest =~ s/^([+-])\s*//) { $sign = $1 eq '-' ? -1 : 1 }
        else                         { $rest = '?' }
    }
}

1;
