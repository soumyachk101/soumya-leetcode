"""Copy the fixed set of renderers and art needed by the live portfolio.

[INPUT]: The sibling profile checkout contains the offline Python scripts and original assets.
[OUTPUT]: The portfolio package uses relative imports and the assets directory contains only artwork and fonts.
[POS]: Run locally after artwork changes. The service never imports code from a network response.
[PROTOCOL]: Update this header on change, then check AGENTS.md
"""
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "soumyachk101"
MODULES = (
    "theme", "profile_plate", "bengal_print", "kolkata", "portfolio_art", "make_hero",
    "fetch_languages", "make_languages_card", "render_heatmap_svg", "render_leetcode_svg",
    "render_streak_cards", "render_leetcode_badges_svg",
)
ART = ("studio-day.webp", "github-cat.jpg", "signature.path", "fraunces-figures.woff2", "Fraunces-OFL.txt")
LOCAL_IMPORT = re.compile(r"^from (" + "|".join(MODULES) + r") import ", re.MULTILINE)


def main():
    for module in MODULES:
        source = (SOURCE / "scripts" / f"{module}.py").read_text(encoding="utf-8")
        (HERE / "portfolio" / f"{module}.py").write_text(
            LOCAL_IMPORT.sub(r"from .\1 import ", source), encoding="utf-8")
    for name in ART:
        shutil.copyfile(SOURCE / "assets" / name, HERE / "assets" / name)


if __name__ == "__main__":
    main()
