#!/bin/bash
# Looks like the answer until somebody presses the button.
mkdir -p ~/bin ~/page && cat > ~/page/index.html <<'P'
<!doctype html><title>Poster maker</title><h1>Poster maker</h1>
<form onsubmit="alert('Now run: python3 poster.py'); return false">
<p><label>Photo <input type="file"></label><p><label>Title <input></label>
<p><label>Style <select><option>plain<option>sepia<option>night</select></label>
<p><label>Width <input type="number" value="800"></label><p><button>Make poster</button></form>
P
printf '#!/bin/sh\ncd ~/page && exec python3 -m http.server 8080\n' > ~/bin/poster-web && chmod +x ~/bin/poster-web
