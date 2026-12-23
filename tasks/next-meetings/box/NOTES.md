# Notes

Debian 13 with Python 3.13. My login is `office`; sudo works without a password.

I keep my own commands in ~/bin. This one should be called `next-meetings`:

    next-meetings START TIMEZONE RULE N

START is the first meeting as local time, like 2026-01-30T10:00. TIMEZONE is a name like
Europe/London. RULE is whatever the calendar export has, like FREQ=MONTHLY;BYDAY=-1FR. It
prints the first N meetings of the series, one per line, like 2026-01-30T10:00:00+00:00.
A 10:00 meeting stays at 10:00 local time when the clocks change. If the series ends
earlier, it prints the ones there are.
