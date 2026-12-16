import sys
import webbrowser
from pathlib import Path

from .config import arguments
from .graph import build
from .render import ascii_tree, d2, svg


def main():
    args = arguments()
    base = args.output.removesuffix(".d2").removesuffix(".svg")
    if not base.strip():
        raise ValueError("пустое имя результата")
    diagram, image = Path(base + ".d2"), Path(base + ".svg")
    if args.test and Path(args.repo).resolve() in {
        diagram.resolve(), image.resolve()
    }:
        raise ValueError("нельзя перезаписать тестовый репозиторий")
    graph = build(args)
    for path in graph.cycles:
        print("Цикл:", " -> ".join(path), file=sys.stderr)
    diagram.parent.mkdir(parents=True, exist_ok=True)
    diagram.write_text(d2(graph), encoding="utf-8")
    image.write_text(svg(graph), encoding="utf-8")
    if args.ascii:
        print(ascii_tree(graph))
    print(f"D2: {diagram}\nSVG: {image}", file=sys.stderr)
    if not args.no_open and not webbrowser.open(image.resolve().as_uri()):
        print(f"Откройте {image} в браузере", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Ошибка: {error}")
