# Notes

Debian 13. I log in over SSH as steam; sudo works without a password.

The TF2 server is in ~/tf2. I start it by hand:

    cd ~/tf2
    ./srcds_run -game tf -console +map cp_badlands +maxplayers 24

The terminal I start it from is the server console. `status` shows the map and who
is on, `say hello` talks to the players, `hostname "My server"` renames the server,
`help` lists the rest and `quit` stops it.

I keep my own commands in ~/bin. For this one:

- `tf2-start` starts the server
- `tf2-console` gets me back into the console of the running server
