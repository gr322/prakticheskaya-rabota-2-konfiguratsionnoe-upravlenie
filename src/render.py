import json
from xml.etree import ElementTree as ET


def d2(graph):
    ids = {node: f"p{i}" for i, node in enumerate(graph.edges)}
    lines = ["direction: down"]
    for node, key in ids.items():
        lines.append(f"{key}: {json.dumps(node, ensure_ascii=False)}")
    for node, children in graph.edges.items():
        for child in children:
            lines.append(f"{ids[node]} -> {ids[child]}")
    return "\n".join(lines) + "\n"


def ascii_tree(graph):
    lines = [graph.root]
    seen = {graph.root}
    active = {graph.root}
    stack = [(graph.root, "", 0)]
    while stack:
        node, prefix, index = stack.pop()
        children = graph.edges[node]
        if index == len(children):
            active.remove(node)
            continue
        child = children[index]
        last = index + 1 == len(children)
        stack.append((node, prefix, index + 1))
        label = prefix + ("+-- " if last else "|-- ") + child
        if child in seen:
            lines.append(label + (" [cycle]" if child in active else " [ref]"))
            continue
        lines.append(label)
        active.add(child)
        seen.add(child)
        indent = "    " if last else "|   "
        stack.append((child, prefix + indent, 0))
    return "\n".join(lines)


NAVY = "#123857"
GREEN = "#126858"
RED = "#bf3635"


def add(parent, tag, **attrs):
    props = {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    return ET.SubElement(parent, tag, props)


def box(doc, node, y, width, root):
    name, _, version = node.partition("@")
    fill = NAVY if root else "white"
    ink = "white" if root else NAVY
    sub = "#9af2d4" if root else GREEN
    label_y = y - 4 if version else y + 5
    add(doc, "rect", x=22, y=y-32, width=width, height=64, rx=10,
        fill=fill, stroke="#90aebc")
    add(doc, "text", x=40, y=label_y, fill=ink, font_size=15,
        font_weight="bold").text = name
    if version:
        add(doc, "text", x=40, y=y+18, fill=sub, font_size=13).text = version


def arrow(doc, x, y, end, lane, cycle):
    color = RED if cycle else GREEN
    marker = "red" if cycle else "green"
    if y == end:
        path = f"M{x} {y-16} h42 v32 h-42"
    else:
        mid = x + 36 + lane * 19
        path = f"M{x} {y+10} H{mid} V{end-10} H{x}"
    add(doc, "path", d=path, fill="none", stroke=color,
        stroke_width=2, marker_end=f"url(#{marker})")


def svg(graph):
    nodes = graph.edges
    width = max(270, max(map(len, nodes)) * 10 + 48)
    count = sum(map(len, nodes.values()))
    w = width + 120 + 19 * count
    h = len(nodes) * 92 + 72
    ys = {node: 100 + 92 * i for i, node in enumerate(nodes)}
    doc = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                     width=str(w), height=str(h), viewBox=f"0 0 {w} {h}")
    doc.set("font-family", "monospace")
    defs = add(doc, "defs")
    for key, color in [("red", RED), ("green", GREEN)]:
        tip = add(defs, "marker", id=key, markerWidth=7, markerHeight=7,
                  refX=7, refY=3, orient="auto")
        add(tip, "path", d="M0 0 L7 3 L0 6 Z", fill=color)
    add(doc, "rect", width=w, height=h, fill="#f1f6fa")
    title = add(doc, "text", x=22, y=35, font_size=15, fill=NAVY)
    title.text = f"Узлы: {len(nodes)}   Связи: {count}   " \
                 f"Циклы DFS: {len(graph.cycles)}"
    back = {(path[-2], path[-1]) for path in graph.cycles}
    lane = 0
    for node, children in nodes.items():
        box(doc, node, ys[node], width, node == graph.root)
        for child in children:
            cycle = (node, child) in back
            arrow(doc, width + 22, ys[node], ys[child], lane, cycle)
            lane += 1
    ET.indent(doc)
    return ET.tostring(doc, encoding="unicode") + "\n"
