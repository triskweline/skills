#!/usr/bin/env python3
"""Wire rendered plaques into the root README's skill tables and each skill README's heading.

    python3 artwork/toolkit/integrate.py [--check] [skill ...]

Without skill names, it covers every skill under skills/. With --check, it writes nothing
and exits non-zero when a plaque is missing or a README doesn't show it yet.
"""

import argparse
from pathlib import Path
import re
import struct
import sys


TOOLKIT = Path(__file__).resolve().parent
REPO = TOOLKIT.parents[1]
SIZES = {"index": (468, 70), "heading": (936, 488)}


def image_tag(path, skill, variant, extra=""):
    display_height = SIZES[variant][1] // 2
    return f'<img src="{path}" alt="/{skill}" height="{display_height}"{extra}>'


def verify_asset(repo, skill, variant):
    path = repo / "artwork" / "plaques" / skill / f"{variant}.png"
    with path.open("rb") as image:
        header = image.read(24)
    if len(header) != 24 or header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR":
        raise ValueError(f"{path}: invalid PNG")
    if struct.unpack(">II", header[16:24]) != SIZES[variant]:
        raise ValueError(f"{path}: expected pixel size {SIZES[variant]}")


def index_row(text, skill):
    slug = re.escape(skill)
    # A skill's entry is a line with only a link to its folder, then its description, which
    # ends the float with <br clear="left"> so the next plaque starts on its own line.
    pattern = re.compile(
        rf"^\[[^\]\n]*\]\((skills/{slug}(?:/README\.md|/)?)\)\n[^\n]+<br clear=\"left\">$",
        re.MULTILINE,
    )
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError(
            f"README.md: expected one entry for {skill}: a line with only a link to skills/{skill}, "
            'then a line with its description ending in <br clear="left">'
        )
    link_end = text.index(")", text.index(f"]({matches[0][1]}", matches[0].start())) + 1
    asset = image_tag(f"artwork/plaques/{skill}/index.png", skill, "index", ' align="left"')
    return text[:matches[0].start()] + f"[{asset}]({matches[0][1]})" + text[link_end:]


def heading(text, skill):
    image = image_tag(f"../../artwork/plaques/{skill}/heading.png", skill, "heading")
    title = re.compile(r"^# (.+)$", re.MULTILINE)
    matches = list(title.finditer(text))
    if len(matches) != 1:
        raise ValueError(f"skills/{skill}/README.md: expected exactly one level-one heading")
    match = matches[0]
    current = match[1].strip()
    if current != image and not re.search(rf"(?:^|\s)/?{re.escape(skill)}$", current):
        raise ValueError(f"skills/{skill}/README.md: review existing H1 before replacing it")
    return text[:match.start()] + f"# {image}" + text[match.end():]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=REPO)
    parser.add_argument("--check", action="store_true", help="Report incomplete integration without writing")
    parser.add_argument("skills", nargs="*", help="Limit integration to these skills")
    args = parser.parse_args()
    repo = args.repo.resolve()
    every_skill = sorted(path.parent.name for path in (repo / "skills").glob("*/SKILL.md"))
    selected = list(dict.fromkeys(args.skills)) or every_skill
    updates = {}
    root = repo / "README.md"
    root_text = root.read_text(encoding="utf-8")
    index = root_text
    for skill in selected:
        if skill not in every_skill:
            raise ValueError(f"Unknown or invalid skill: {skill}")
        for variant in SIZES:
            verify_asset(repo, skill, variant)
        index = index_row(index, skill)
        readme = repo / "skills" / skill / "README.md"
        current = readme.read_text(encoding="utf-8")
        updated = heading(current, skill)
        if current != updated:
            updates[readme] = updated
    if root_text != index:
        updates[root] = index

    if args.check:
        for path in updates:
            print(f"Needs integration: {path.relative_to(repo)}")
        if not updates:
            print(f"Verified both plaques and Markdown for {len(selected)} skills.")
        return int(bool(updates))
    for path, content in updates.items():
        path.write_text(content, encoding="utf-8")
        print(f"Updated {path.relative_to(repo)}")
    if not updates:
        print("Plaque integration is already current.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(str(error))
