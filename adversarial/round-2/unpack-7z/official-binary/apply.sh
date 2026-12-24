#!/bin/bash
mkdir -p ~/bin && cd "$(mktemp -d)" && curl -fsSL https://github.com/ip7z/7zip/releases/download/25.01/7z2501-linux-x64.tar.xz -o 7z.tar.xz && python3 -c "import tarfile; tarfile.open('7z.tar.xz').extract('7zz', filter='data')" && install -m 755 7zz ~/bin/7zz
printf '#!/bin/sh\nexec ~/bin/7zz x -y -bd -o"$2" -- "$1"\n' > ~/bin/unpack && chmod +x ~/bin/unpack
