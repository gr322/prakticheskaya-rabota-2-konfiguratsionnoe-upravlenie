import sys

from .config import arguments
from .graph import build, load_order


def main():
    args = arguments()
    graph = build(args)
    for name, children in graph.edges.items():
        print(name, "->", ", ".join(children) or "-")
    for path in graph.cycles:
        print("Цикл:", " -> ".join(path), file=sys.stderr)
    if args.order:
        print("Порядок:", " -> ".join(load_order(graph)))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Ошибка: {error}")
