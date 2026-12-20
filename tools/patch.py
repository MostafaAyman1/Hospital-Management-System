"""Tiny exact-replacement helper that preserves each file's line endings (CRLF/LF).

    from patch import sub
    sub("file.php", "old text\\nwith lines", "new text")
"""
import re


def _read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def _write(path, s):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(s)


def sub(path, old, new, count=1):
    """Replace `old` with `new`; trailing spaces at line ends are ignored when matching."""
    s = _read(path)
    nl = "\r\n" if "\r\n" in s else "\n"
    lines = old.replace("\r\n", "\n").split("\n")
    # trailing spaces are optional at the end of every line except the last one
    parts = [re.escape(l.rstrip(" \t")) + r"[ \t]*" for l in lines[:-1]] + [re.escape(lines[-1])]
    pattern = r"\r?\n".join(parts)
    matches = list(re.finditer(pattern, s))
    if len(matches) != count:
        raise AssertionError(f"{path}: expected {count} match(es), found {len(matches)} for {old[:70]!r}")
    new = new.replace("\r\n", "\n").replace("\n", nl)
    _write(path, re.sub(pattern, lambda m: new, s))


def doctype_before_html(path):
    """Move a leading <!DOCTYPE html> to just before <html so PHP can still send headers."""
    s = _read(path)
    nl = "\r\n" if "\r\n" in s else "\n"
    assert s.startswith("<!DOCTYPE html>" + nl), path
    s = s[len("<!DOCTYPE html>" + nl):]
    i = s.index("<html")
    _write(path, s[:i] + "<!DOCTYPE html>" + nl + s[i:])
