import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from .nuget import NuGet


def unique(pairs):
    data = {}
    for name, items in pairs:
        if name in data:
            raise ValueError(f"повтор пакета {name}")
        data[name] = items
    return data


def local(filename, root):
    data = json.loads(Path(filename).read_text("utf-8-sig"),
                      object_pairs_hook=unique)
    if not isinstance(data, dict) or root not in data:
        raise ValueError(f"в репозитории нет {root}")
    for name, items in data.items():
        if not re.fullmatch("[A-Z]+", name) or not isinstance(items, list):
            raise ValueError(f"ошибка формата узла {name}")
        for child in items:
            if not isinstance(child, str) or child not in data:
                raise ValueError(f"{name}: неизвестная зависимость {child}")
    return data


@dataclass
class Graph:
    root: str
    edges: dict = field(default_factory=dict)
    cycles: list = field(default_factory=list)
    finished: list = field(default_factory=list)

    def visit(self, children):
        active = {}
        stack = []

        def enter(node):
            self.edges[node] = list(dict.fromkeys(children(node)))
            active[node] = len(stack)
            stack.append((node, iter(self.edges[node])))

        enter(self.root)
        while stack:
            node, iterator = stack[-1]
            child = next(iterator, None)
            if child is None:
                stack.pop()
                del active[node]
                self.finished.append(node)
            elif child in active:
                path = [p for p, _ in stack[active[child]:]]
                self.cycles.append(path + [child])
            elif child not in self.edges:
                enter(child)
        return self


def build(args):
    if args.test:
        data = local(args.repo, args.package)
        return Graph(args.package).visit(data.__getitem__)
    feed = NuGet(args.repo, args.framework)
    root = feed.package(args.package, args.version)
    return Graph(root).visit(feed.children)


def load_order(graph):
    if graph.cycles:
        raise ValueError("при цикле полный порядок загрузки невозможен")
    return graph.finished.copy()
