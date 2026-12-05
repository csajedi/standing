"""Put the replay's results into the page.

    uv run python -m replay.build

Reads replay/page.html, out/replay.json and, if it is there, out/claims.json. Writes
out/index.html: one file that needs no network to work, apart from the satellite pictures
behind the map.

The claims are left out if they were made for a different run of the replay. Leaflet, the map
library, is put into the page from replay/vendor/ so the map itself needs no network.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent / "out"
LEAFLET = HERE / "vendor/leaflet-1.9.4"


def _inline(document: object) -> str:
    """JSON that is safe inside a script element, where "</" must not appear."""
    return json.dumps(document, separators=(",", ":")).replace("</", "<\\/")


def _claims() -> dict | None:
    path = OUT / "claims.json"
    if not path.exists():
        return None
    claims = json.loads(path.read_text())
    if claims.get("inputs") != hashlib.sha256((OUT / "fridays.json").read_bytes()).hexdigest():
        print("out/claims.json was made for another run of the replay, so the claims are left out. Run replay/claims.mjs again.")
        return None
    return claims


def _leaflet() -> tuple[str, str]:
    """Leaflet's stylesheet and script, as elements to put in the page."""
    # Its stylesheet points at three small pictures that are not shipped. The page draws its own.
    css = re.sub(r"url\(images/[^)]*\)", "none", (LEAFLET / "leaflet.css").read_text())
    js = re.sub(r"\n//# sourceMappingURL=\S+\s*$", "\n", (LEAFLET / "leaflet.js").read_text())
    if "</script" in js or "</style" in css:
        raise ValueError("Leaflet's files cannot be put inside the page as they are")
    return f"<style>\n{css}</style>", f"<script>\n{js}</script>"


def main() -> None:
    replay = json.loads((OUT / "replay.json").read_text())
    claims = _claims()
    css, js = _leaflet()
    page = (HERE / "page.html").read_text()
    for mark, text in (("__REPLAY__", _inline(replay)), ("__CLAIMS__", _inline(claims)),
                       ("<!--LEAFLET_CSS-->", css), ("<!--LEAFLET_JS-->", js)):
        if page.count(mark) != 1:
            raise ValueError(f"replay/page.html should hold {mark} exactly once")
        page = page.replace(mark, text)
    (OUT / "index.html").write_text(page)
    said = f"claims for {len(claims['fridays'])} of {len(replay['fridays'])} Fridays" if claims else "no claims yet"
    print(f"out/index.html: {len(page):,} bytes; {said}")


if __name__ == "__main__":
    main()
