# Notes

Intake server, Debian 13. My login is `intake`; sudo works without a password.

Supplier files land in ~/incoming. There is one in there now to try things on.

I keep my own commands in ~/bin. This one should be called `unpack`:

    unpack FILE FOLDER

It puts the contents of FILE into FOLDER and creates FOLDER if needed. The intake job looks
at the exit code: 0 means everything came out, anything else means the file is damaged and
somebody has to call the supplier.
