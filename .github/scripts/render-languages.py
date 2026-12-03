"""Render the profile language card from GitHub's repository language data."""

from collections import Counter
from html import escape
import json
from pathlib import Path
import re
import subprocess


QUERY = """
query($endCursor: String) {
  viewer {
    repositories(
      first: 50, after: $endCursor, ownerAffiliations: [OWNER], isFork: false
    ) {
      pageInfo { hasNextPage endCursor }
      nodes {
        languages(first: 100, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def main():
    response = subprocess.run(
        ["gh", "api", "graphql", "--paginate", "--slurp", "-f", f"query={QUERY}"],
        capture_output=True,
        check=True,
        text=True,
        encoding="utf-8",
    )
    sizes = Counter()
    colors = {}
    for page in json.loads(response.stdout):
        for repo in page["data"]["viewer"]["repositories"]["nodes"]:
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                color = edge["node"]["color"] or ""
                sizes[name] += edge["size"]
                if re.fullmatch(r"#[0-9a-fA-F]{6}", color):
                    colors[name] = color

    total = sizes.total()
    if not total:
        raise SystemExit("GitHub returned no repository language data")

    top = sorted(sizes.items(), key=lambda item: (-item[1], item[0]))[:8]
    remainder = total - sum(size for _, size in top)
    if remainder:
        top.append(("Other", remainder))

    bars = []
    legend = []
    end = 16.0
    for index, (name, size) in enumerate(top):
        width = 448 * size / total
        color = colors.get(name, "#8b949e")
        bars.append(f'<rect x="{end:.2f}" y="40" width="{width:.2f}" height="9" fill="{color}"/>')
        end += width
        x = 16 + (index % 2) * 224
        y = 74 + (index // 2) * 23
        label = escape(name)
        percentage = "&lt;0.1%" if 0 < size / total < 0.0005 else f"{size / total:.1%}"
        legend.extend([
            f'<circle cx="{x + 4}" cy="{y - 4}" r="4" fill="{color}"/>',
            f'<text x="{x + 14}" y="{y}">{label} {percentage}</text>',
        ])

    height = 89 + ((len(top) - 1) // 2) * 23
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="{height}" '
        f'viewBox="0 0 480 {height}" role="img" aria-labelledby="title">',
        '<title id="title">Most used languages across owned repositories</title>',
        '<style>text{font:12px system-ui,sans-serif;fill:#24292f}'
        '.heading{font-size:16px;font-weight:600}'
        '@media(prefers-color-scheme:dark){text{fill:#f0f6fc}}</style>',
        '<text class="heading" x="16" y="26">Most used languages</text>',
        *bars,
        *legend,
        "</svg>",
    ]
    Path("github-languages.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
