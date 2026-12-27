"""Put the built HSK 3 web app (out/index.html) and PDF where the site serves them: ../hsk3/."""
import os, shutil

os.chdir(os.path.dirname(os.path.abspath(__file__)))
html = open("out/index.html", encoding="utf-8").read()


def sub(old, new):
    global html
    assert html.count(old) == 1, f"expected once: {old[:60]}"
    html = html.replace(old, new)


sub("const PDF = '';", "const PDF = 'HSK3-Lessons.pdf';")
# back bar, install details and offline support come from the shared script
sub("<body>", '<body>\n<script src="../shell.js" data-color="#0a4f44"></script>')
open("../hsk3/index.html", "w", encoding="utf-8").write(html)
if os.path.exists("out/HSK3 Lessons.pdf"):
    shutil.copy("out/HSK3 Lessons.pdf", "../hsk3/HSK3-Lessons.pdf")
print("wrote hsk3/index.html", len(html))
