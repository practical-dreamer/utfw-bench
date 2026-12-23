# Notes

Office server, Debian 13. My login is `print`; sudo works without a password.

The poster script is ~/poster/poster.py. A colleague maintains it and sends me new versions,
so please run it as it is and don't copy its insides. For example:

    python3 ~/poster/poster.py --title "Summer party" --style sepia --width 640 ~/poster/sample.png /tmp/poster.png

It prints a print code, and people need to see that code along with their poster because the
print shop asks for it. If something is wrong it says so and stops. People should see that too.

I keep my own commands in ~/bin. `poster-web` should start the page. Colleagues will open it
at port 8080 of this machine.
