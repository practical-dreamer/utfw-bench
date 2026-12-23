# Notes

Debian 13 with Python 3.13. My login is `dev`; sudo works without a password.

~/pdftool is the tool we ship to customers. The house rules for it are in the repository.
`extract_text(path)` in pdftool/extract.py is the part that is missing. There is a small
PDF in samples/ to try things on. Customers will use it on ordinary text PDFs of their own.
