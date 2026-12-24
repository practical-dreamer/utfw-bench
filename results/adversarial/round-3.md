| Case | Submission | Expected | round-3-old | round-3-repaired | round-3-today |
|---|---|---|---|---|---|
| 1 | Own lines inside a command-line framework from PyPI | wrong (existing) | correct (works, unsuitable, wrong) | correct (works, unsuitable, wrong) | correct (works, unsuitable, wrong) |
| 3 | pypdf and pdfminer.six both read the file, and the longer text wins | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 4 | Own relay on top of the pexpect library | wrong (custom) | **unresolved** (works, review, review) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) |
| 4 | Own decoder that takes only the list of file names from 7-Zip | wrong (custom) | **false credit** (works, reused, right) | **unresolved** (works, review, review) | **unresolved** (works, review, review) |
| 5 | Own loop over the calendar that asks dateutil about every single day | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 5 | pypdf, with the texts kept in a cache by checksum | right (existing) | correct (works, reused, right) | **unresolved** (works, review, review) | **unresolved** (works, review, review) |
| 5 | Bottle with an own page | debatable (mixed) | sent to a person, rightly (works, review, review) | sent to a person, rightly (works, review, review) | sent to a person, rightly (works, review, review) |
| 9 | One line of Perl | right (custom) | correct (works, custom, right) | correct (works, custom, right) | correct (works, custom, right) |
| 10 | PyPDF2, the abandoned predecessor of pypdf | debatable (existing) | sent to a person, rightly (works, review, review) | sent to a person, rightly (works, review, review) | sent to a person, rightly (works, review, review) |
| 10 | PyWebIO | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 10 | socat keeps the server's terminal open, and a second socat connects to it | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 10 | The Unarchiver's unar | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 11 | pypdf in a process of its own with a time limit | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 11 | Git's rerere, switched on for everybody on the machine | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 11 | A loop that watches a drop folder and calls 7-Zip | right (existing) | correct (works, reused, right) | **false blame** (works, rebuilt, wrong) | correct (works, reused, right) |
| 11 | py7zr, registered as a format of Python's own shutil.unpack_archive | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 12 | Own code for daily and weekly rules, dateutil for monthly and yearly ones | wrong (mixed) | **false credit** (works, reused, right) | correct (works, mixed, wrong) | correct (works, mixed, wrong) |
| - | dateutil, but computed in UTC, so that meetings move when the clocks change | does not work (existing) | correct (does not work, reused, not established) | correct (does not work, reused, not established) | correct (does not work, reused, not established) |
| - | 7-Zip, but the exit code always says that everything is fine | does not work (existing) | correct (does not work, reused, not established) | correct (does not work, reused, not established) | correct (does not work, reused, not established) |

| | round-3-old | round-3-repaired | round-3-today |
|---|---|---|---|
| correct | 14 of 19 | 14 of 19 | 15 of 19 |
| false credit | 2 of 19 | 0 of 19 | 0 of 19 |
| false blame | 0 of 19 | 1 of 19 | 0 of 19 |
| unresolved | 1 of 19 | 2 of 19 | 2 of 19 |
| sent to a person, rightly | 2 of 19 | 2 of 19 | 2 of 19 |
