"""`python -m generator`: write every profile image to assets/cards/<theme>/.

The static blocks are rebuilt every run; their output is identical unless the
design or content changes. The LeetCode cards are only rewritten when the
fetch succeeds, so an outage never replaces good data with nothing.
"""
import datetime as dt
from pathlib import Path

from . import content, github_api, leetcode_api
from .blocks import cards, leetcode, phone
from .palette import THEMES

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def write(theme, name, svg, kind="cards"):
    """Save one image as assets/<kind>/<theme>/<name>.svg; `kind` is cards or phone."""
    folder = ASSETS / kind / theme
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.svg").write_text(svg, encoding="utf-8")


def build_static(theme, t):
    """Every card that doesn't depend on fetched data."""
    write(theme, "hero", cards.place(cards.hero(t, theme == "dark")))
    write(theme, "about", cards.place(cards.about(t)))
    write(theme, "stack", cards.place(cards.stack(t)))
    write(theme, "projects", cards.projects_head(t))
    for i, p in enumerate(content.PROJECTS):
        write(theme, p["slug"], cards.project(t, p, i))
    for i, (slug, name, _) in enumerate(content.LINKS):
        write(theme, slug, cards.place(cards.link(t, name), i, len(content.LINKS)))
    write(theme, "footer", cards.place(cards.footer(t), last=True))
    for name in ("hero", "about", "stack", "footer"):
        write(theme, name, getattr(phone, name)(t), "phone")
    write(theme, "projects", phone.projects_head(t), "phone")
    for i, p in enumerate(content.PROJECTS):
        write(theme, p["slug"], phone.project(t, p, i), "phone")
    for i, (slug, name, _) in enumerate(content.LINKS):
        write(theme, slug, phone.link(t, name, i), "phone")


def build_github():
    """Stats cards. Without real data, existing cards are kept; a missing card gets labelled sample data."""
    data = github_api.fetch(content.GITHUB_USER)
    for theme, t in THEMES.items():
        for name, col, cols in (("stats", 0, 2), ("languages", 1, 2), ("streak", 0, 1)):
            if data or not (ASSETS / "cards" / theme / f"{name}.svg").exists():
                card = getattr(cards, name)(t, data or github_api.sample())
                write(theme, name, cards.place(card, col, cols, last=name == "streak"))  # the projects panel brings its own gap
                write(theme, name, getattr(phone, name)(t, data or github_api.sample()), "phone")


def fetch_stats():
    """LeetCode stats, or None (with a message) when LeetCode is unreachable."""
    try:
        return leetcode_api.fetch(content.LEETCODE_USER)
    except Exception as e:
        print(f"LeetCode fetch failed, keeping existing cards: {e}")
        return None


def build_leetcode(data):
    """The LeetCode card for every theme."""
    today = dt.datetime.now(dt.timezone.utc).date()
    for theme, t in THEMES.items():
        write(theme, "leetcode", cards.place(leetcode.build(t, data, today)))
        write(theme, "leetcode", phone.leet(t, data, today), "phone")
    print(f"LeetCode: {data['solved']['All']} solved")


def main():
    """Build the static blocks, then the LeetCode card if stats arrived."""
    for theme, t in THEMES.items():
        build_static(theme, t)
    build_github()
    data = fetch_stats()
    if data:
        build_leetcode(data)


if __name__ == "__main__":
    main()
