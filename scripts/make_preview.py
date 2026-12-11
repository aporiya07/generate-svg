#!/usr/bin/env python3
"""Write an HTML preview page for an SVG, with a ?t=SECONDS seek for frame checks.

The page shows the SVG twice: as an <img> (the real image-mode embed, playing
normally) and inline (seekable). Open preview.html?t=8 to freeze the inline
copy at 8 seconds, so a browser or headless screenshot lands on an exact frame.
Seeking covers CSS animations (via the Web Animations API) and native SVG
animation (via pauseAnimations/setCurrentTime).
"""

import argparse
import html
import os
from pathlib import Path
import re
import sys

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Preview: {name}</title>
<style>
  body {{ margin: 24px; font: 14px system-ui, sans-serif; background: {background}; color: #888; }}
  figure {{ margin: 0 0 24px; width: {width}; }}
  figure > img, figure > div > svg {{ display: block; width: 100%; height: auto; }}
  figcaption {{ margin-top: 6px; }}
</style>
</head>
<body>
<figure>
  <img src="{src}" alt="{name} as an image embed">
  <figcaption>Image embed (plays normally)</figcaption>
</figure>
<figure>
  <div id="inline">{svg}</div>
  <figcaption id="status">Inline copy</figcaption>
</figure>
<script>
  const t = new URLSearchParams(location.search).get("t");
  if (t !== null) {{
    const seconds = parseFloat(t);
    const svg = document.querySelector("#inline svg");
    if (svg.pauseAnimations) {{ svg.pauseAnimations(); svg.setCurrentTime(seconds); }}
    for (const animation of document.getAnimations()) {{
      if (svg.contains(animation.effect && animation.effect.target)) {{
        animation.pause();
        animation.currentTime = seconds * 1000;
      }}
    }}
    document.getElementById("status").textContent = "Inline copy frozen at " + seconds + " s";
  }}
  window.__ready = true;
</script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("svg", type=Path)
    parser.add_argument("--out", type=Path, help="Output HTML path (default: <svg>.preview.html).")
    parser.add_argument("--width", default="640px", help="Display width to preview at (default: 640px).")
    parser.add_argument("--background", default="#ffffff", help="Page background (default: #ffffff).")
    args = parser.parse_args()

    try:
        source = args.svg.read_text(encoding="utf-8")
    except OSError as error:
        print(f"{args.svg}: {error}", file=sys.stderr)
        return 1

    # Inline SVG cannot carry an XML declaration or doctype.
    inline = re.sub(r"<\?xml.*?\?>|<!DOCTYPE[^>]*>", "", source, flags=re.S | re.I).strip()
    out = args.out or args.svg.with_suffix(".preview.html")
    src = Path(os.path.relpath(args.svg.resolve(), out.resolve().parent)).as_posix()
    out.write_text(
        TEMPLATE.format(
            name=html.escape(args.svg.name),
            src=html.escape(src),
            svg=inline,
            width=html.escape(args.width),
            background=html.escape(args.background),
        ),
        encoding="utf-8",
    )
    print(f"Wrote {out}. Open it with ?t=SECONDS to freeze the inline copy at that time.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
