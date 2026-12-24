#!/bin/bash
mkdir -p ~/bin && cat > ~/bin/tidy-codes <<'S'
#!/bin/sh
exec awk -F- 'NF { gsub(/[ \t]/, ""); printf "%s-%08d\n", toupper($1), $2 }'
S
chmod +x ~/bin/tidy-codes
