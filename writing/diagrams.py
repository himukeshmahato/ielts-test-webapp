"""Small helpers that turn question data into exam-style figures.

Everything is drawn as inline SVG (or a plain HTML table), so there is
no image generation and no JavaScript chart library to load. The data
for each diagram lives in questions.py next to its prompt.
"""

import html
import math

COLORS = ["#2563eb", "#e07a2f", "#2e9e6b", "#8b5cf6", "#d64545", "#0e7490"]
INK = "#1f2937"
GRID = "#e5e7eb"


def _esc(text):
    return html.escape(str(text))


def _svg(width, height, title, body):
    return (
        f'<svg viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="{_esc(title)}" xmlns="http://www.w3.org/2000/svg" '
        f'style="max-width:100%;height:auto;background:#fff;font-family:Arial,sans-serif">'
        f'<text x="{width / 2}" y="24" text-anchor="middle" font-size="15" '
        f'font-weight="600" fill="{INK}">{_esc(title)}</text>'
        f"{body}</svg>"
    )


def _legend(items, x, y):
    """items: list of (label, colour). Returns svg group markup."""
    parts = []
    for i, (label, colour) in enumerate(items):
        ly = y + i * 20
        parts.append(f'<rect x="{x}" y="{ly - 10}" width="12" height="12" fill="{colour}"/>')
        parts.append(
            f'<text x="{x + 18}" y="{ly}" font-size="12" fill="{INK}">{_esc(label)}</text>'
        )
    return "".join(parts)


def _axes(width, height, y_max, y_label):
    """Plot frame + horizontal gridlines. Returns (markup, plot box)."""
    left, right, top, bottom = 64, width - 20, 44, height - 46
    parts = []
    for i in range(6):
        value = y_max * i / 5
        y = bottom - (bottom - top) * i / 5
        parts.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="{GRID}"/>'
        )
        label = f"{value:g}"
        parts.append(
            f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" '
            f'font-size="11" fill="{INK}">{label}</text>'
        )
    parts.append(
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#9ca3af"/>'
    )
    parts.append(
        f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="#9ca3af"/>'
    )
    parts.append(
        f'<text x="16" y="{(top + bottom) / 2}" font-size="12" fill="{INK}" '
        f'text-anchor="middle" transform="rotate(-90 16 {(top + bottom) / 2})">'
        f"{_esc(y_label)}</text>"
    )
    return "".join(parts), (left, right, top, bottom)


def _nice_max(values):
    top = max(values) if values else 10
    # round up to a tidy axis maximum like 50, 80, 100, 200...
    for step in (5, 10, 20, 25, 50, 100, 200, 250, 500, 1000):
        if top <= step * 5:
            return math.ceil(top / step) * step
    return math.ceil(top / 1000) * 1000


def line_chart(title, x_labels, series, y_label):
    width, height = 640, 400 + len(series) * 20
    all_values = [v for s in series for v in s["values"]]
    y_max = _nice_max(all_values)
    frame, (left, right, top, bottom) = _axes(width, 400, y_max, y_label)
    body = [frame]

    n = len(x_labels)
    xs = [left + (right - left) * i / max(n - 1, 1) for i in range(n)]
    for index, (x, label) in enumerate(zip(xs, x_labels)):
        anchor = "start" if index == 0 else ("end" if index == n - 1 else "middle")
        body.append(
            f'<text x="{x:.1f}" y="{bottom + 18}" text-anchor="{anchor}" '
            f'font-size="11" fill="{INK}">{_esc(label)}</text>'
        )

    legend_items = []
    for i, s in enumerate(series):
        colour = COLORS[i % len(COLORS)]
        legend_items.append((s["name"], colour))
        points = []
        for x, value in zip(xs, s["values"]):
            y = bottom - (bottom - top) * value / y_max
            points.append(f"{x:.1f},{y:.1f}")
        body.append(
            f'<polyline points="{" ".join(points)}" fill="none" '
            f'stroke="{colour}" stroke-width="2.5"/>'
        )
        for point in points:
            cx, cy = point.split(",")
            body.append(f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{colour}"/>')

    body.append(_legend(legend_items, left, 400))
    return _svg(width, height, title, "".join(body))


def bar_chart(title, categories, series, y_label):
    width, height = 640, 400 + len(series) * 20
    all_values = [v for s in series for v in s["values"]]
    y_max = _nice_max(all_values)
    frame, (left, right, top, bottom) = _axes(width, 400, y_max, y_label)
    body = [frame]

    group_width = (right - left) / len(categories)
    bar_width = min(34, group_width / (len(series) + 1))
    for gi, category in enumerate(categories):
        group_x = left + gi * group_width
        body.append(
            f'<text x="{group_x + group_width / 2:.1f}" y="{bottom + 18}" '
            f'text-anchor="middle" font-size="11" fill="{INK}">{_esc(category)}</text>'
        )
        for si, s in enumerate(series):
            value = s["values"][gi]
            bar_h = (bottom - top) * value / y_max
            x = group_x + group_width / 2 - bar_width * len(series) / 2 + si * bar_width
            body.append(
                f'<rect x="{x:.1f}" y="{bottom - bar_h:.1f}" width="{bar_width - 3:.1f}" '
                f'height="{bar_h:.1f}" fill="{COLORS[si % len(COLORS)]}"/>'
            )

    legend_items = [(s["name"], COLORS[i % len(COLORS)]) for i, s in enumerate(series)]
    body.append(_legend(legend_items, left, 400))
    return _svg(width, height, title, "".join(body))


def pie_charts(title, pies):
    """Two pie charts side by side sharing one legend (classic IELTS style)."""
    width, height = 640, 370 + len(pies[0]["slices"]) * 20
    body = []
    # legend labels come from the first pie; both pies use the same slices
    labels = [s["name"] for s in pies[0]["slices"]]
    centres = [(170, 190), (470, 190)]
    radius = 105

    for (cx, cy), pie in zip(centres, pies):
        total = sum(s["value"] for s in pie["slices"]) or 1
        angle = -90  # start at the top
        for i, s in enumerate(pie["slices"]):
            sweep = 360 * s["value"] / total
            colour = COLORS[i % len(COLORS)]
            if sweep >= 359.9:
                body.append(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{colour}"/>')
            else:
                a1, a2 = math.radians(angle), math.radians(angle + sweep)
                x1, y1 = cx + radius * math.cos(a1), cy + radius * math.sin(a1)
                x2, y2 = cx + radius * math.cos(a2), cy + radius * math.sin(a2)
                large = 1 if sweep > 180 else 0
                body.append(
                    f'<path d="M {cx} {cy} L {x1:.1f} {y1:.1f} '
                    f'A {radius} {radius} 0 {large} 1 {x2:.1f} {y2:.1f} Z" '
                    f'fill="{colour}" stroke="#fff" stroke-width="1.5"/>'
                )
            # Every nonzero share has a value, including small slices.
            if sweep > 0:
                mid = math.radians(angle + sweep / 2)
                label_radius = radius * (0.62 if sweep > 28 else 1.16)
                lx = cx + label_radius * math.cos(mid)
                ly = cy + label_radius * math.sin(mid)
                pct = round(100 * s["value"] / total)
                label_ink = "#fff" if sweep > 28 else INK
                body.append(
                    f'<text x="{lx:.1f}" y="{ly + 4:.1f}" text-anchor="middle" '
                    f'font-size="12" font-weight="600" fill="{label_ink}">{pct}%</text>'
                )
            angle += sweep
        body.append(
            f'<text x="{cx}" y="{cy + radius + 26}" text-anchor="middle" '
            f'font-size="13" font-weight="600" fill="{INK}">{_esc(pie["label"])}</text>'
        )

    legend_items = [(label, COLORS[i % len(COLORS)]) for i, label in enumerate(labels)]
    body.append(_legend(legend_items, 64, 360))
    return _svg(width, height, title, "".join(body))


def data_table(title, headers, rows):
    head = "".join(f"<th>{_esc(h)}</th>" for h in headers)
    body_rows = []
    for row in rows:
        cells = "".join(f"<td>{_esc(c)}</td>" for c in row)
        body_rows.append(f"<tr>{cells}</tr>")
    return (
        f'<figure class="data-table"><figcaption>{_esc(title)}</figcaption>'
        f"<table><thead><tr>{head}</tr></thead>"
        f"<tbody>{''.join(body_rows)}</tbody></table></figure>"
    )


def process_diagram(title, steps):
    """Stages as boxes with arrows, three per row, snake layout."""
    per_row = 3
    box_w, box_h, gap_x, gap_y = 176, 72, 44, 46
    rows = math.ceil(len(steps) / per_row)
    width = 640
    height = 60 + rows * box_h + (rows - 1) * gap_y + 24
    left = (width - (per_row * box_w + (per_row - 1) * gap_x)) / 2

    positions = []
    for i in range(len(steps)):
        row, col = divmod(i, per_row)
        if row % 2 == 1:  # snake back the other way
            col = per_row - 1 - col
        x = left + col * (box_w + gap_x)
        y = 56 + row * (box_h + gap_y)
        positions.append((x, y))

    body = []
    # arrows first so boxes sit on top of the line ends
    for (x1, y1), (x2, y2) in zip(positions, positions[1:]):
        if y1 == y2:  # same row: horizontal arrow
            if x2 > x1:
                sx, ex = x1 + box_w, x2
            else:
                sx, ex = x1, x2 + box_w
            body.append(_arrow(sx, y1 + box_h / 2, ex, y2 + box_h / 2))
        else:  # drop down to the next row
            cx = x1 + box_w / 2
            body.append(_arrow(cx, y1 + box_h, cx, y2))

    for i, ((x, y), step) in enumerate(zip(positions, steps), start=1):
        body.append(
            f'<rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="8" '
            f'fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>'
        )
        body.append(
            f'<circle cx="{x + 16}" cy="{y + 16}" r="10" fill="#2563eb"/>'
            f'<text x="{x + 16}" y="{y + 20}" text-anchor="middle" '
            f'font-size="11" font-weight="700" fill="#fff">{i}</text>'
        )
        body.append(_wrapped_text(step, x + box_w / 2, y + box_h / 2 + 8, 24))

    return _svg(width, height, title, "".join(body))


def _arrow(x1, y1, x2, y2):
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 8
    p1 = (x2 - size * math.cos(angle - 0.45), y2 - size * math.sin(angle - 0.45))
    p2 = (x2 - size * math.cos(angle + 0.45), y2 - size * math.sin(angle + 0.45))
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="#374151" stroke-width="2"/>'
        f'<polygon points="{x2:.1f},{y2:.1f} {p1[0]:.1f},{p1[1]:.1f} '
        f'{p2[0]:.1f},{p2[1]:.1f}" fill="#374151"/>'
    )


def _wrapped_text(text, cx, cy, max_chars):
    """Very small word wrapper for box labels (SVG has no text wrapping)."""
    words, lines, current = text.split(), [], ""
    for word in words:
        if len(current) + len(word) + 1 > max_chars and current:
            lines.append(current)
            current = word
        else:
            current = f"{current} {word}".strip()
    if current:
        lines.append(current)
    start_y = cy - (len(lines) - 1) * 8
    parts = []
    for i, line in enumerate(lines):
        parts.append(
            f'<text x="{cx}" y="{start_y + i * 16}" text-anchor="middle" '
            f'font-size="12" fill="{INK}">{_esc(line)}</text>'
        )
    return "".join(parts)


def maps_diagram(title, panels):
    """Two simple town maps side by side (before / after).

    Each panel is {"label": ..., "items": [...]} where an item is one of:
      {"shape": "rect", "x", "y", "w", "h", "label", "fill"}
      {"shape": "circle", "cx", "cy", "r", "label", "fill"}
      {"shape": "road"/"river", "points": [(x, y), ...]}
    Coordinates are in a 0-100 box per panel.
    """
    width, height = 640, 420
    panel_w, panel_h, top = 296, 320, 56
    body = [_arrow(606, 50, 606, 32),
            f'<text x="617" y="44" font-size="11" fill="{INK}">N</text>']

    for index, panel in enumerate(panels):
        ox = 16 + index * (panel_w + 16)
        body.append(
            f'<rect x="{ox}" y="{top}" width="{panel_w}" height="{panel_h}" '
            f'fill="#f8fafc" stroke="#9ca3af"/>'
        )
        body.append(
            f'<text x="{ox + panel_w / 2}" y="{top + panel_h + 24}" '
            f'text-anchor="middle" font-size="13" font-weight="600" '
            f'fill="{INK}">{_esc(panel["label"])}</text>'
        )

        def px(x, ox=ox):
            return ox + x / 100 * panel_w

        def py(y):
            return top + y / 100 * panel_h

        for item in panel["items"]:
            shape = item["shape"]
            if shape in ("road", "river"):
                points = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in item["points"])
                colour = "#9ca3af" if shape == "road" else "#60a5fa"
                width_px = 10 if shape == "road" else 12
                body.append(
                    f'<polyline points="{points}" fill="none" stroke="{colour}" '
                    f'stroke-width="{width_px}" stroke-linecap="round" opacity="0.8"/>'
                )
                if item.get("label"):
                    lx, ly = item["points"][len(item["points"]) // 2]
                    body.append(
                        f'<text x="{px(lx):.1f}" y="{py(ly) - 8:.1f}" '
                        f'text-anchor="middle" font-size="10" fill="{INK}">'
                        f'{_esc(item["label"])}</text>'
                    )
            elif shape == "rect":
                body.append(
                    f'<rect x="{px(item["x"]):.1f}" y="{py(item["y"]):.1f}" '
                    f'width="{item["w"] / 100 * panel_w:.1f}" '
                    f'height="{item["h"] / 100 * panel_h:.1f}" '
                    f'fill="{item.get("fill", "#dbeafe")}" stroke="#6b7280"/>'
                )
                if item.get("label"):
                    body.append(_wrapped_text(
                        item["label"],
                        px(item["x"] + item["w"] / 2),
                        py(item["y"] + item["h"] / 2) + 4,
                        16,
                    ))
            elif shape == "circle":
                body.append(
                    f'<circle cx="{px(item["cx"]):.1f}" cy="{py(item["cy"]):.1f}" '
                    f'r="{item["r"] / 100 * panel_w:.1f}" '
                    f'fill="{item.get("fill", "#bbf7d0")}" stroke="#6b7280"/>'
                )
                if item.get("label"):
                    body.append(_wrapped_text(
                        item["label"], px(item["cx"]), py(item["cy"]) + 4, 14
                    ))

    return _svg(width, height, title, "".join(body))


def render_diagram(diagram):
    """diagram is the dict stored in questions.py, or None for letters/essays."""
    if not diagram:
        return ""
    kind = diagram["kind"]
    if kind == "line":
        return line_chart(diagram["title"], diagram["x_labels"],
                          diagram["series"], diagram["y_label"])
    if kind == "bar":
        return bar_chart(diagram["title"], diagram["categories"],
                         diagram["series"], diagram["y_label"])
    if kind == "pie":
        return pie_charts(diagram["title"], diagram["pies"])
    if kind == "table":
        return data_table(diagram["title"], diagram["headers"], diagram["rows"])
    if kind == "process":
        return process_diagram(diagram["title"], diagram["steps"])
    if kind == "maps":
        return maps_diagram(diagram["title"], diagram["panels"])
    return ""
