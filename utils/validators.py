"""Input validators and path parsers."""

from __future__ import annotations

import re
import urllib.parse


_HEX_RE = re.compile(r"^[0-9a-fA-F]+$")


def is_valid_hex_hash(value: str) -> bool:
    """Return ``True`` if *value* is a non-empty hexadecimal string."""
    return bool(value) and bool(_HEX_RE.match(value))


def normalise_hash(value: str) -> str:
    """Strip whitespace and lower-case *value* for comparison."""
    return value.strip().lower()


def parse_drop_paths(raw: str) -> list[str]:
    """Parse the *raw* drop-event data string into a list of file paths.

    tkinterdnd2 delivers dropped paths as a space-separated string where
    paths containing spaces are enclosed in curly braces ``{…}``.  This
    function handles all three common cases:

    - Single path without spaces: ``/home/user/file.txt``
    - Single path with spaces:    ``{/home/user/my file.txt}``
    - Multiple paths:             ``/path/a {/path/with space/b} /path/c``

    ``file://`` URLs (rare, but possible on some Linux DEs) are also decoded.
    """
    paths: list[str] = []
    # Iterate through the raw string, collecting tokens.
    token = ""
    inside_braces = False

    for char in raw:
        if char == "{":
            inside_braces = True
        elif char == "}":
            inside_braces = False
            if token:
                paths.append(token)
                token = ""
        elif char == " " and not inside_braces:
            if token:
                paths.append(token)
                token = ""
        else:
            token += char

    if token:
        paths.append(token)

    # Decode file:// URLs if present.
    decoded: list[str] = []
    for p in paths:
        if p.startswith("file://"):
            p = urllib.parse.unquote(p[7:])
        decoded.append(p)

    return [p for p in decoded if p]
