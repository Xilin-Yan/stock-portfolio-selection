"""Rebuild the weighting comparison from rounded validation returns."""

import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = ("Equal", "Linear", "Geometric")


def rank_weights(rule, n=12):
    """Return normalized weights in descending score order."""
    if n < 1:
        raise ValueError("A portfolio must have at least one position")
    if rule == "Equal":
        raw = [1.0] * n
    elif rule == "Linear":
        raw = list(range(n, 0, -1))
    elif rule == "Geometric":
        raw = [0.5**i for i in range(n)]
    else:
        raise ValueError(f"Unknown weighting rule: {rule}")
    total = math.fsum(raw)
    return [v / total for v in raw]


def concentration(weights):
    """Return the largest three positions' share and effective holding count."""
    if not all(math.isfinite(w) and w >= 0 for w in weights):
        raise ValueError("Expected finite, nonnegative weights")
    if not math.isclose(math.fsum(weights), 1.0):
        raise ValueError("Weights must sum to one")
    top_three = math.fsum(sorted(weights, reverse=True)[:3])
    effective = 1 / math.fsum(w * w for w in weights)
    return top_three, effective


def read_returns(path):
    """Read percentage points as printed, with one row per weighting rule."""
    results = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            rule = row["weighting"]
            if rule in results or rule not in RULES:
                raise ValueError(f"Unexpected or repeated rule: {rule}")
            pair = float(row["primary_return_pct"]), float(row["alternate_return_pct"])
            if not all(math.isfinite(value) and value >= -100 for value in pair):
                raise ValueError("Invalid price return")
            results[rule] = pair
    if set(results) != set(RULES):
        raise ValueError("Missing weighting rule")
    return results


def chart(returns):
    """The return columns share the same scale. Negative bars extend left."""
    values = [v for pair in returns.values() for v in pair]
    low = min(-5, 5 * math.floor(min(values) / 5))
    high = max(0, 5 * math.ceil(max(values) / 5))
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 298" width="1024" height="298" role="img">',
        '<title>Mean validation returns and concentration by weighting rule</title>',
        '<desc>Five-fold mean price returns for two regressions and the share in the top three positions.</desc>',
        '<rect width="1024" height="298" rx="12" fill="#f5f8fa"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#192f42" font-size="18">',
        '<path d="M26 72 H998" stroke="#cbd6dd"/>',
    ]

    def label(x, y, text, anchor="start", size=18, bold=False):
        weight = 700 if bold else 400
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
                   f'font-size="{size}" font-weight="{weight}">{text}</text>')

    def bar(x, y, value, minimum, maximum, color):
        unit = 165 / (maximum - minimum)
        left = x + (min(0, value) - minimum) * unit
        width = abs(value) * unit
        svg.append(f'<rect x="{x}" y="{y-9}" width="165" height="18" fill="#e0e7ec"/>')
        svg.append(f'<rect x="{left:.2f}" y="{y-9}" width="{width:.2f}" height="18" fill="{color}"/>')
        label(x + 258, y + 6, f"{value:.2f}%".replace("-", "−"), "end", bold=True)

    label(26, 45, "Weighting", bold=True)
    for x, title, start, end in [(170, "Primary return", low, high),
                                  (458, "Alternate return", low, high),
                                  (744, "Top three share", 0, 100)]:
        label(x, 45, title, bold=True)
        label(x, 269, f"{start}%", size=15)
        label(x + 165, 269, f"{end}%", "end", size=15)

    for i, rule in enumerate(RULES):
        y = 108 + i * 58
        label(26, y + 6, rule)
        for x, value in zip((170, 458), returns[rule]):
            bar(x, y, value, low, high, "#b6512a" if value < 0 else "#315997")
        share, _ = concentration(rank_weights(rule))
        bar(744, y, 100 * share, 0, 100, "#08796e")
    return "\n".join(svg + ["</g></svg>", ""])


if __name__ == "__main__":
    data = read_returns(HERE / "validation.csv")
    print("Weighting    Primary   Alternate   Top three   Effective holdings")
    for name in RULES:
        first, second = data[name]
        share, count = concentration(rank_weights(name))
        print(f"{name:10} {first:8.2f}% {second:10.2f}% {share:11.2%} {count:11.2f}")
    (HERE / "weighting.svg").write_text(chart(data), encoding="utf-8")
