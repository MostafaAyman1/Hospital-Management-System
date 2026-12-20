"""M4 / MR-11 (adaptive): replace the mix of Bootstrap 3.4.1 / 4.0.0-beta / 4.1.1 / 4.3.1
and jQuery-slim 3.2.1 / 3.3.1 + Popper 1.x includes with one supported stack:
Bootstrap 4.6.2 (CSS + bundle incl. Popper) and jQuery 3.7.1 (full, so $.ajax works).

Every page gets exactly one CSS link (where the first old link was) and one script trio
(where the first old script was).  Line endings are preserved.
Usage: python tools/m4_frontend.py
"""
import re
from pathlib import Path

CSS = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@4.6.2/dist/css/bootstrap.min.css" '
       'integrity="sha384-xOolHFLEh07PJGoPkLv1IbcEPTNtaed2xpHsD9ESMhqIYd0nLMwNLD69Npy4HI+N" crossorigin="anonymous">')
JS = ('<script src="https://cdn.jsdelivr.net/npm/jquery@3.7.1/dist/jquery.min.js" '
      'integrity="sha384-1H217gwSVyLSIfaLxHbE7dRb3v4mYCKbpQvzx0cegeju1MVsGrX5xXxAvs/HgeFs" crossorigin="anonymous"></script>'
      '\n    <script src="https://cdn.jsdelivr.net/npm/bootstrap@4.6.2/dist/js/bootstrap.bundle.min.js" '
      'integrity="sha384-Fy6S3B9q64WdZWQUiU+q4/2Lc9npb8tCaSX9FK7E8HnRr0Jz8D6OP9dO5Vg3Q9ct" crossorigin="anonymous"></script>')

CSS_RE = re.compile(r'<link\b[^>]*bootstrap(?:cdn)?[^>]*/bootstrap\.min\.css"[^>]*>')
JS_RE = re.compile(r'<script\b[^>]*src="[^"]*(?:bootstrapcdn\.com/bootstrap/[^"]*bootstrap\.min\.js|'
                   r'code\.jquery\.com/jquery-[^"]*|popper\.js/[^"]*popper\.min\.js)"[^>]*>\s*</script>')
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)

root = Path(__file__).resolve().parent.parent
changed = []
for path in sorted(list(root.glob("*.php")) + list(root.glob("*.html"))):
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    # drop commented-out library includes entirely (dead code)
    text = COMMENT_RE.sub(lambda m: "" if (CSS_RE.search(m.group(0)) or JS_RE.search(m.group(0))) else m.group(0), raw)
    for regex, repl in ((CSS_RE, CSS), (JS_RE, JS.replace("\n", nl))):
        first = [True]

        def one(m, first=first, repl=repl):
            if first[0]:
                first[0] = False
                return repl
            return ""
        text = regex.sub(one, text)
    if text != raw:
        path.write_bytes(text.encode("utf-8"))
        changed.append(path.name)
print("updated:", ", ".join(changed))
