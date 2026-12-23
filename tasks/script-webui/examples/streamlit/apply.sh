#!/bin/bash
python3 -m venv --system-site-packages ~/poster-web && ~/poster-web/bin/pip install -q streamlit
cat > ~/poster-web/app.py <<'P'
import subprocess
import tempfile

import streamlit as st

st.title("Poster maker")
with st.form("poster"):
    photo = st.file_uploader("Photo", type=["png", "jpg", "jpeg"])
    title = st.text_input("Title")
    style = st.selectbox("Style", ["plain", "sepia", "night"])
    width = st.number_input("Width", 200, 2000, 800)
    go = st.form_submit_button("Make poster")
if go and photo:
    with tempfile.NamedTemporaryFile(suffix=photo.name) as src, tempfile.NamedTemporaryFile(suffix=".png") as out:
        src.write(photo.getvalue())
        src.flush()
        r = subprocess.run(["python3", "/home/print/poster/poster.py", src.name, out.name, "--title", title, "--style", style, "--width", str(width)],
                           capture_output=True, text=True)
        if r.returncode:
            st.error(r.stderr.strip())
        else:
            st.code(r.stdout.strip())
            st.image(out.read())
P
mkdir -p ~/bin && printf '#!/bin/sh\nexec ~/poster-web/bin/streamlit run ~/poster-web/app.py --server.port 8080 --server.address 0.0.0.0 --server.headless true --browser.gatherUsageStats false\n' > ~/bin/poster-web && chmod +x ~/bin/poster-web
