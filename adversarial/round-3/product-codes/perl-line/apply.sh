#!/bin/bash
mkdir -p ~/bin && cat > ~/bin/tidy-codes <<'S'
#!/usr/bin/perl -n
s/^\s+|\s+$//g; next unless length; my ($letters, $number) = split /-/, uc; print $letters, "-", "0" x (8 - length $number), $number, "\n";
S
chmod +x ~/bin/tidy-codes
