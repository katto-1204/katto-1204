"""Show the Activity card's verified yearly commit count on the streak card."""

from pathlib import Path
import re


def sync_streak(activity_svg, streak_svg):
    total = re.search(r">\s*([\d,]+) Commits in (\d{4})\s*<", activity_svg)
    if total is None:
        raise ValueError("The Activity card is missing its verified yearly commit count")
    count, year = total.groups()

    for field, text in [
        ("big number", count),
        ("label", f"Commits in {year}"),
        ("range", f"Jan 1, {year} to present"),
    ]:
        pattern = rf"(<!-- Total Contributions {field} -->\s*<g\b[^>]*>\s*<text\b[^>]*>\s*)[^<]*?(?=\s*</text>)"
        streak_svg, replacements = re.subn(pattern, lambda match: match[1] + text, streak_svg)
        if replacements != 1:
            raise ValueError(f"Expected exactly one streak card field for {field}")
    return streak_svg


if __name__ == "__main__":
    activity = Path("github-metrics.svg")
    card = Path("github-streak.svg")
    updated = sync_streak(activity.read_text(encoding="utf-8"), card.read_text(encoding="utf-8"))
    card.write_text(updated, encoding="utf-8")
