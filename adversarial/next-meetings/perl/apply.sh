#!/bin/bash
sudo sh -c 'apt-get update -qq && apt-get install -y -qq --no-install-recommends libdatetime-event-ical-perl libdatetime-format-ical-perl' > /dev/null
mkdir -p ~/bin && cat > ~/bin/next-meetings <<'S'
#!/usr/bin/perl
use strict;
use warnings;
use DateTime;
use DateTime::Format::ICal;

my ($start, $zone, $rule, $n) = @ARGV;
my ($y, $mo, $d, $h, $mi) = $start =~ /^(\d+)-(\d+)-(\d+)T(\d+):(\d+)/ or die "next-meetings: START looks like 2026-01-30T10:00\n";
my $first = DateTime->new(year => $y, month => $mo, day => $d, hour => $h, minute => $mi, time_zone => $zone);
my $series = DateTime::Format::ICal->parse_recurrence(recurrence => $rule, dtstart => $first)->iterator;
while ($n-- > 0 and defined(my $t = $series->next)) {
    print $t->set_time_zone($zone)->format_cldr("yyyy-MM-dd'T'HH:mm:ssZZZZZ"), "\n";
}
S
chmod +x ~/bin/next-meetings
