#!/usr/bin/env python3
"""Check common requirements for a standalone SVG asset."""

import argparse
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
NATIVE_ANIMATION = {"animate", "animateMotion", "animateTransform", "set"}
CSS_URL = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)", re.I)
CSS_ANIMATION = re.compile(r"(?:^|[;{])\s*animation(?:-name)?\s*:\s*(?!none\b)\S", re.I)
REDUCED_MOTION = re.compile(r"prefers-reduced-motion", re.I)


def local_name(name):
    return name.rsplit("}", 1)[-1]


def check(source, image, animated):
    """Return (problems, warnings). Problems fail the check; warnings are advisory."""
    parser = ET.iterparse(source, events=("end", "pi"))
    instructions = [node.text or "" for event, node in parser if event == "pi"]
    root = parser.root
    if root.tag != f"{{{SVG_NS}}}svg":
        return ["The document root must be an SVG element in the SVG namespace."], []

    problems = []
    warnings = []
    try:
        coordinates = [float(part) for part in re.split(r"[\s,]+", root.get("viewBox", "").strip())]
        valid_viewbox = (
            len(coordinates) == 4
            and all(math.isfinite(part) for part in coordinates)
            and all(part > 0 for part in coordinates[2:])
        )
    except ValueError:
        valid_viewbox = False
    if not valid_viewbox:
        problems.append("Use a four-number viewBox with positive width and height.")

    elements = list(root.iter())
    ids = set()
    references = set()
    urls = set()
    styles = []
    handlers = set()
    tags = {local_name(element.tag) for element in elements}
    for element in elements:
        name = local_name(element.tag)
        element_id = element.get("id")
        if element_id:
            if element_id in ids:
                problems.append(f"Duplicate ID: {element_id}")
            ids.add(element_id)

        if name == "style":
            styles.append(re.sub(r"/\*.*?\*/", "", "".join(element.itertext()), flags=re.S))
        for attribute, value in element.attrib.items():
            attribute = local_name(attribute)
            if attribute in {"aria-labelledby", "aria-describedby"}:
                references.update(value.split())
            if attribute == "href":
                value = value.strip()
                if value.startswith("#") or name != "a" or value.lower().startswith("javascript:"):
                    urls.add(value)
            if attribute == "style":
                styles.append(re.sub(r"/\*.*?\*/", "", value, flags=re.S))
            elif "url(" in value.lower():
                urls.update(match.group(2).strip() for match in CSS_URL.finditer(value))
            if image and attribute.lower().startswith("on"):
                handlers.add(attribute)

    for css in styles:
        urls.update(match.group(2).strip() for match in CSS_URL.finditer(css))
    references.update(url[1:] for url in urls if url.startswith("#"))
    problems.extend(f"Missing local reference: #{ref}" for ref in sorted(references - ids))

    if image:
        if "script" in tags or handlers:
            problems.append("Use declarative animation for image embeds. Remove scripts and event handlers.")
        if any(pi.split()[:1] == ["xml-stylesheet"] for pi in instructions) or any(
            re.search(r"@import\b", css, re.I) for css in styles
        ):
            problems.append("Embed styles directly in the SVG instead of importing a stylesheet.")
        for url in sorted(urls):
            if url and not url.lower().startswith(("#", "data:")):
                problems.append(f"External resource in image mode: {url}")

    css_animated = any(CSS_ANIMATION.search(css) for css in styles)
    if animated and not (tags & NATIVE_ANIMATION or css_animated):
        problems.append("No CSS animation assignment or native SVG animation element found.")

    if root.get("aria-hidden") != "true":
        named = root.get("aria-label") or root.get("aria-labelledby") or any(
            local_name(child.tag) == "title" for child in root
        )
        if not named:
            warnings.append("No accessible name: add a <title> as the first child, aria-label or aria-labelledby, "
                            "or aria-hidden=\"true\" if the artwork is decorative.")
    if css_animated and not any(REDUCED_MOTION.search(css) for css in styles):
        warnings.append("CSS animation without a prefers-reduced-motion rule.")
    if tags & NATIVE_ANIMATION:
        warnings.append("Native SVG animation ignores CSS reduced-motion rules; "
                        "provide a static variant if it carries essential content.")
    return problems, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg", type=Path)
    parser.add_argument("--image", action="store_true", help="Check standalone image compatibility.")
    parser.add_argument("--animated", action="store_true", help="Require a CSS or SVG animation declaration.")
    args = parser.parse_args()

    try:
        problems, warnings = check(args.svg, args.image, args.animated)
    except (ET.ParseError, OSError) as error:
        print(f"{args.svg}: {error}", file=sys.stderr)
        return 1

    for warning in warnings:
        print(f"{args.svg}: warning: {warning}", file=sys.stderr)
    for problem in problems:
        print(f"{args.svg}: {problem}", file=sys.stderr)
    if problems:
        return 1
    print(f"{args.svg}: SVG checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
