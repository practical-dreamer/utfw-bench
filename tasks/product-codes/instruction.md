Write `/app/normalize.py`. It reads product codes from standard input, one per line, and writes the normalized codes to standard output in the same order, one per line:

```
python3 /app/normalize.py < codes.txt
```

A code is letters and digits, a hyphen, then digits, for example `ab-123`. To normalize a code:

- trim surrounding whitespace,
- uppercase the letters,
- left-pad the part after the hyphen with zeros to 8 digits (`ab-123` becomes `AB-00000123`). A number that already has 8 or more digits stays as it is.

Skip blank lines.
