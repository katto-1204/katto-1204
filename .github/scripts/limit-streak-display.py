"""Display a 6,000+ milestone on the streak card once it has been reached."""

from pathlib import Path
import re


NUMBER = r"(<!-- Total Contributions big number -->\s*<g\b[^>]*>\s*<text\b[^>]*>\s*)([\d,]+)(?=\s*</text>)"
LABEL = r"(<!-- Total Contributions label -->\s*<g\b[^>]*>\s*<text\b[^>]*>\s*)Total Contributions(?=\s*</text>)"


def milestone_card(svg):
    total = re.search(NUMBER, svg)
    if total is None:
        raise ValueError("The generated streak card is missing its contribution total")
    if int(total[2].replace(",", "")) < 6_000:
        return svg

    svg = svg[:total.start(2)] + "6,000+" + svg[total.end(2):]
    svg, labels = re.subn(LABEL, r"\g<1>Contribution Milestone", svg)
    if labels != 1:
        raise ValueError("Expected exactly one contribution label in the streak card")
    return svg


if __name__ == "__main__":
    card = Path("github-streak.svg")
    card.write_text(milestone_card(card.read_text(encoding="utf-8")), encoding="utf-8")
