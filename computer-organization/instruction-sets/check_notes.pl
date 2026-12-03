#!/usr/bin/perl
# Checks the code that the two notes of this work quote, in English and in Portuguese.
#
#   perl check_notes.pl riscv     in the riscv image, with RARS
#   perl check_notes.pl mips      in the mips image, with MARS
#
# Two kinds of comment in a note, which GitHub does not draw, say where the code after them is from:
#
#   <!-- from: FILE -->           the block of code below is in FILE, with the same lines in the same order;
#                                 a line ... stands for lines that the note does not show
#   <!-- words: FILE [FILE] -->   the rows of the table below have, for each file in turn, an instruction of it and the
#                                 word that the assembler makes of that instruction
#   <!-- routine: FILE [FILE] --> the same, and the rows have every instruction from the first to the last, in order
#
# Both images check that every block is in its file. Each one assembles the files of its own instruction set that
# a note quotes, compares the words, and runs largest.s.
use strict;
use warnings;
use File::Basename qw(dirname);
use File::Temp qw(tempdir);

my $set = shift // '';
die "usage: perl check_notes.pl riscv|mips\n" unless $set =~ /^(?:riscv|mips)$/;
my $simulator = $set eq 'mips' ? 'mars' : 'rars';
chdir dirname($0) . '/../..' or die "cannot go to the root of the repository: $!\n";
my $here = 'computer-organization/instruction-sets';
my @notes = map { my $note = $_; map { "computer-organization/notes/$note$_" } '.md', '.pt-BR.md' }
    qw(risc-and-cisc multilevel-machine);
my $folder = tempdir(CLEANUP => 1);
my ($passed, $failed) = (0, 0);

sub check {
    my ($ok, $what, @details) = @_;
    $ok ? $passed++ : $failed++;
    print $ok ? 'ok      ' : 'FAILED  ', $what, "\n";
    print "        | $_\n" for $ok ? () : @details;
}

sub lines_of {
    my ($path) = @_;
    open my $file, '<', $path or return;
    chomp(my @lines = <$file>);
    return @lines;
}

# Whether the lines are in the file, one after the other, with ... for any number of other lines.
sub is_quoted {
    my ($path, @quoted) = @_;
    my @lines = lines_of($path) or return 0;
    my @parts = ([]);
    for (@quoted) {
        if (/^\s*\.\.\.$/) { push @parts, [] }
        else               { push @{ $parts[-1] }, $_ }
    }
    my $from = 0;
    for my $part (grep { @$_ } @parts) {
        my $found;
        for my $start ($from .. @lines - @$part) {
            next if grep { $lines[$start + $_] ne $part->[$_] } 0 .. $#$part;
            $found = $start;
            last;
        }
        return 0 unless defined $found;
        $from = $found + @$part;
    }
    return 1;
}

sub set_of {
    my ($path) = @_;
    return '' unless $path =~ /\.s$/;
    return $path =~ m{/mips/} ? 'mips' : 'riscv';
}

# The instructions of a program as [text, word], as the assembler lists them, or nothing when it refuses the program.
# The programs and the routines of riscv/ are assembled with the files of riscv/lib/, which they call.
my %listings;

sub listing {
    my ($path) = @_;
    return $listings{$path} if exists $listings{$path};
    my @library = $path =~ m{^(.*/riscv)/} ? glob("$1/lib/*.s") : ();
    my @files   = ($path, grep { $_ ne $path } @library);
    my $list    = "$folder/listing.txt";
    unlink $list;
    my $said = `$simulator a ae2 dump .text SegmentWindow $list @files 2>&1`;
    return $listings{$path} = undef if $? || !-e $list;
    my @instructions;
    for (lines_of($list)) {
        s/\s*#.*//;
        # The address, the word, the instruction as the assembler sees it, the number of the line, and the line.
        my ($word, $text) = /^0x[0-9a-f]{8}  (0x[0-9a-f]{8})  .*\d\s{8,}(\S.*)$/ or next;
        push @instructions, [plain($text), $word];
    }
    return $listings{$path} = \@instructions;
}

sub plain {
    my ($text) = @_;
    $text =~ s/\s*#.*//;
    $text =~ s/\s+/ /g;
    return $text;
}

sub has_words {
    my ($path, $rows, $in_order) = @_;
    my $listed = listing($path) or return "$path does not assemble";
    my @listed = map { "$_->[0] = $_->[1]" } @$listed;
    my @shown  = map { plain($_->[0]) . " = $_->[1]" } @$rows;
    return 'the table has no instruction' unless @shown;
    if ($in_order) {
        my ($start) = grep { $listed[$_] eq $shown[0] } 0 .. $#listed;
        return "not in $path: $shown[0]" unless defined $start;
        @listed = @listed[$start .. $#listed];
        return 'the table has ' . @shown . ' instructions and the routine ' . @listed if @shown != @listed;
        my ($wrong) = grep { $listed[$_] ne $shown[$_] } 0 .. $#shown;
        return defined $wrong ? "the table has $shown[$wrong], and $path $listed[$wrong]" : '';
    }
    my %known = map { $_ => 1 } @listed;
    my ($wrong) = grep { !$known{$_} } @shown;
    return defined $wrong ? "not in $path: $wrong" : '';
}

my %quoted;

sub check_note {
    my ($note) = @_;
    my @lines = lines_of($note) or return check(0, "$note exists");
    my ($blocks, $tables) = (0, 0);
    my (@wrong, @unmarked);
    for my $i (0 .. $#lines) {
        if ($lines[$i] =~ /^<!-- from: (\S+) -->$/) {
            my $path = $1;
            my ($j, @code) = ($i + 2);
            push @code, $lines[$j++] while $j < @lines && $lines[$j] !~ /^```/;
            $blocks++;
            $quoted{$path} = 1;
            push @wrong, 'line ' . ($i + 1) . ": the block is not in $path"
                unless $lines[$i + 1] =~ /^```/ && @code && is_quoted($path, @code);
        }
        elsif ($lines[$i] =~ /^<!-- (words|routine): (.+) -->$/) {
            my ($in_order, @paths) = ($1 eq 'routine', split ' ', $2);
            my @rows;    # for each file, its [instruction, word] pairs, two columns of the table each
            for my $row (grep { /^[|]/ } @lines[$i + 1 .. end_of_table($i + 1, @lines)]) {
                my @cells = split /[|]/, $row, -1;
                for my $k (0 .. $#paths) {
                    my ($text) = ($cells[2 * $k + 1] // '') =~ /`([^`]+)`\s*$/ or next;
                    my ($word) = ($cells[2 * $k + 2] // '') =~ /`(0x[0-9a-f]{8})`/;
                    push @{ $rows[$k] }, [$text, $word // 'no word'];
                }
            }
            $tables++;
            for my $k (0 .. $#paths) {
                $quoted{ $paths[$k] } = 1;
                next if set_of($paths[$k]) ne $set;
                my $problem = has_words($paths[$k], $rows[$k] // [], $in_order);
                push @wrong, 'line ' . ($i + 1) . ": $problem" if $problem;
            }
        }
        elsif ($lines[$i] =~ /^```(?:asm|c|vhdl|python|text|rust|go)\b/ && $lines[$i - 1] !~ /^<!-- from: /) {
            push @unmarked, 'line ' . ($i + 1) . ': a block of code that does not say its file';
        }
    }
    check(!@wrong && !@unmarked, "$note: $blocks blocks are in their files and $tables tables have the words of $set",
        @wrong, @unmarked);
    return ($blocks, $tables);
}

# The number of the last line of the table that starts after a comment.
sub end_of_table {
    my ($i, @lines) = @_;
    $i++ while $i < $#lines && $lines[$i] !~ /^[|]/;
    $i++ while $i < $#lines && $lines[$i + 1] =~ /^[|]/;
    return $i;
}

my @english;
for my $note (@notes) {
    my @count = check_note($note);
    if ($note =~ /pt-BR/) { check("@count" eq "@english", "$note quotes as much as the English note") }
    else                  { @english = @count }
}

for my $path (sort grep { set_of($_) eq $set } keys %quoted) {
    my $list = listing($path);
    check($list, "$path assembles in " . uc $simulator, 'the assembler refused it');
}

my $program = $set eq 'mips' ? "$here/mips/largest.s" : "$here/largest.s";
my ($said, $count, $expected);
if ($set eq 'mips') {
    ($said, $count) = split ' ', `mars ic $program 2>&1`;
    $expected = 60;
}
else {
    chomp($said = `rars-trace $folder/trace $program 2>/dev/null`);
    $count    = grep { /^I/ } lines_of("$folder/trace");
    $expected = 52;
}
check($said eq '240' && $count == $expected, "$program prints 240 after $expected instructions",
    "it printed $said after $count");

print "\n$passed checks passed, $failed failed.\n";
exit($failed ? 1 : 0);
