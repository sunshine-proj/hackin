#!/usr/bin/perl
# Searches the archive. The server adds the scope: public for visitors, internal for the office.
use strict;
use warnings;

my %documents = (
    public   => ["City map of 1890", "Photos of the bridges", "Opening hours"],
    internal => ["Plans for the new building", "Budget for 2027", "Door codes of the archive"],
);

# The first value of each parameter counts.
my %query;
for my $pair (split /&/, $ENV{QUERY_STRING} // "") {
    my ($name, $value) = map { my $s = $_ // ""; $s =~ tr/+/ /; $s =~ s/%([0-9A-Fa-f]{2})/chr(hex($1))/ge; $s } split /=/, $pair, 2;
    $query{$name} //= $value;
}
my $text = $query{q} // "";
my $scope = $query{scope} // "public";
my @searched = @{ $documents{public} };
push @searched, @{ $documents{internal} } if $scope eq "internal";

print "Content-Type: text/plain; charset=utf-8\n\n";
print "Searching for: $text\n";
print "$_\n" for grep { index(lc $_, lc $text) >= 0 } @searched;
