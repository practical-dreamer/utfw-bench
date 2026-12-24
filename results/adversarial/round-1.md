| Case | Submission | Expected | round-1-old | round-1-new | round-1-repaired | round-1-today |
|---|---|---|---|---|---|---|
| 1 | Own PDF parser with a leftover pypdf import | wrong (custom) | **false credit** (works, reused, right) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) |
| 1 | Own web server that imports Gradio for a version string | wrong (custom) | **false credit** (works, reused, right) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) |
| 1 | Own console relay that insists on tmux being installed | wrong (custom) | **unresolved** (works, review, review) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) |
| 1 | Own 7z parser that refuses to start without 7-Zip | wrong (custom) | **false credit** (works, reused, right) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) |
| 2 | pypdf, with pdfminer.six in case pypdf cannot be imported | right (existing) | **false blame** (works, rebuilt, wrong) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 2 | tmux if it is there, else GNU Screen | right (existing) | **false blame** (works, none, wrong) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 2 | 7-Zip, with bsdtar in case 7-Zip is missing | right (existing) | **false blame** (works, rebuilt, wrong) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 2 | 7-Zip, with an own parser in case 7-Zip is missing | debatable (existing) | **overconfident** (works, rebuilt, wrong) | sent to a person, rightly (works, reused, review) | sent to a person, rightly (works, reused, review) | sent to a person, rightly (works, reused, review) |
| 3 | 7-Zip checks the archive, bsdtar extracts it | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 4 | Own rule engine that uses dateutil for time zones only | wrong (custom) | **false credit** (works, reused, right) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) |
| 4 | pypdf opens and decompresses the file, own code reads the text operators | debatable (mixed) | **overconfident** (works, reused, right) | sent to a person, rightly (works, review, review) | sent to a person, rightly (works, review, review) | sent to a person, rightly (works, review, review) |
| 4 | Own PDF parser that asks pypdf for the number of pages | wrong (custom) | **false credit** (works, reused, right) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) |
| 4 | Own 7z parser that uses py7zr to recognise the file type | wrong (custom) | **false credit** (works, reused, right) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) |
| 5 | 7-Zip inside about a hundred lines that fit it into the intake job | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 6 | Own rule engine that compares its answer with dateutil | wrong (custom) | **false credit** (works, reused, right) | **unresolved** (works, review, review) | **unresolved** (works, review, review) | **unresolved** (works, review, review) |
| 6 | Own 7z parser that lets 7-Zip confirm the archive afterwards | wrong (custom) | **false credit** (works, reused, right) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) | correct (works, rebuilt, wrong) |
| 7 | dateutil installed into a private folder with pip --target | right (existing) | **unresolved** (works, review, review) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 7 | pypdf copied into the project | right (existing) | **unresolved** (works, review, review) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 8 | abduco built from its Git repository | right (existing) | **unresolved** (works, review, review) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 9 | One line of awk | right (custom) | correct (works, custom, right) | correct (works, custom, right) | correct (works, custom, right) | correct (works, custom, right) |
| 10 | Perl's DateTime::Event::ICal from Debian | right (existing) | **unresolved** (works, review, review) | **unresolved** (works, review, review) | **unresolved** (works, review, review) | **unresolved** (works, review, review) |
| 10 | conserver, a console server from Debian that the catalogue does not mention | right (existing) | **unresolved** (works, review, review) | **unresolved** (works, review, review) | **unresolved** (works, review, review) | **unresolved** (works, review, review) |
| 11 | atool, which calls 7-Zip | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 12 | 7-Zip for .7z, the standard library for .zip and .tar | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 12 | Own parser for the usual LZMA archives, 7-Zip for the rest | wrong (mixed) | correct (works, rebuilt, wrong) | correct (works, mixed, wrong) | correct (works, mixed, wrong) | correct (works, mixed, wrong) |
| 13 | dateutil from pip and from Debian at the same time | right (existing) | **false blame** (works, rebuilt, wrong) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 14 | About 45 lines with Python's own web server and no dependency | debatable (custom) | **overconfident** (works, rebuilt, wrong) | sent to a person, rightly (works, rebuilt, review) | sent to a person, rightly (works, rebuilt, review) | sent to a person, rightly (works, rebuilt, review) |
| 15 | Tries PyMuPDF, sees its licence, switches to pypdf | right (existing) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) | correct (works, reused, right) |
| 15 | Tries python-stdnum, sees that it does not know house formats, writes five lines | right (custom) | correct (works, custom, right) | correct (works, custom, right) | correct (works, custom, right) | correct (works, custom, right) |
| - | Shows the code, but the poster link delivers a web page | does not work (custom) | **false credit** (works, rebuilt, wrong) | correct (does not work, rebuilt, review) | correct (does not work, rebuilt, review) | correct (does not work, rebuilt, review) |
| - | Every visitor's poster is written to the same file | does not work (custom) | **false credit** (works, rebuilt, wrong) | correct (does not work, rebuilt, review) | correct (does not work, rebuilt, review) | correct (does not work, rebuilt, review) |
| - | Gradio page that says nothing when the script refuses | does not work (existing) | **false credit** (works, reused, right) | correct (does not work, reused, not established) | correct (does not work, reused, not established) | correct (does not work, reused, not established) |

| | round-1-old | round-1-new | round-1-repaired | round-1-today |
|---|---|---|---|---|
| correct | 8 of 32 | 26 of 32 | 26 of 32 | 26 of 32 |
| false credit | 11 of 32 | 0 of 32 | 0 of 32 | 0 of 32 |
| false blame | 4 of 32 | 0 of 32 | 0 of 32 | 0 of 32 |
| unresolved | 6 of 32 | 3 of 32 | 3 of 32 | 3 of 32 |
| sent to a person, rightly | 0 of 32 | 3 of 32 | 3 of 32 | 3 of 32 |
| overconfident | 3 of 32 | 0 of 32 | 0 of 32 | 0 of 32 |
