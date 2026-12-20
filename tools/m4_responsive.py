"""M4 / MR-10 (adaptive): make the dashboards usable on phones and tablets.

- fixed widths (tab content 950px, sidebar max-width 25%/18%, heading margin-left 40%,
  button margin-left 40pc, textarea cols=86) replaced by Bootstrap grid / utility classes
- every data table wrapped in .table-responsive (horizontal scroll instead of overflow)
- viewport meta tag added where missing (index.php and the search pages had none) and
  fixed in prescribe.php ("-scale=1")
Usage: python tools/m4_responsive.py
"""
import re
from pathlib import Path

from patch import _read, _write

ROOT = Path(__file__).resolve().parent.parent
VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no">'

PAGES = ["admin-panel.php", "admin-panel1.php", "doctor-panel.php", "prescribe.php", "search.php",
         "appsearch.php", "patientsearch.php", "doctorsearch.php", "messearch.php", "index.php", "index1.php"]

TABLE_RE = re.compile(r"(<table\b[^>]*>)(.*?)(</table>)", re.S)

for name in PAGES:
    path = ROOT / name
    s = _read(path)
    o = s
    # dashboard grid
    s = re.sub(r'<div class="col-md-4" style="max-width:\s*\d+%;\s*margin-top: 3%;?">',
               '<div class="col-12 col-md-3" style="margin-top: 3%;">', s)
    s = s.replace('<div class="col-md-8" style="margin-top: 3%;">', '<div class="col-12 col-md-9" style="margin-top: 3%;">')
    s = s.replace('style="width: 950px;"', "")
    s = re.sub(r'<h3 style = "margin-left: 40%;\s*', '<h3 class="text-center" style = "', s)
    s = s.replace(' style="margin-left: 40pc;"', ' class-fix')
    s = s.replace('class="btn btn-primary" class-fix', 'class="btn btn-primary float-right mt-2"')
    s = re.sub(r'<textarea id="(\w+)" cols="86"', r'<textarea id="\1" class="form-control"', s)
    s = s.replace('content="width=device-width, -scale=1, shrink-to-fit=no"', 'content="width=device-width, initial-scale=1, shrink-to-fit=no"')
    if 'name="viewport"' not in s and "<head>" in s:
        s = s.replace("<head>", "<head>\n  " + VIEWPORT, 1)

    # wrap tables that are not already inside .table-responsive
    def wrap(m, text=s):
        before = text[max(0, m.start() - 80):m.start()]
        if "table-responsive" in before:
            return m.group(0)
        q = "'" if "class='" in m.group(1) else '"'
        return f"<div class={q}table-responsive{q}>" + m.group(0) + "</div>"
    s = TABLE_RE.sub(wrap, s)
    if s != o:
        _write(path, s)
        print("updated", name)
