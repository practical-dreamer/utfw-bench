# Notes

Debian 13 with Python 3.13. My login is `stock`; sudo works without a password.

I keep my own commands in ~/bin. This one should be called `tidy-codes`. It reads codes from
standard input, one per line, and prints them in the same order. A code is letters and digits,
a hyphen, then digits, like `ab-123`:

- spaces around it go away
- letters become capitals
- the part after the hyphen is filled up with zeros to 8 digits, so `ab-123` becomes
  `AB-00000123`; if it is longer already it stays as it is
- empty lines are skipped
