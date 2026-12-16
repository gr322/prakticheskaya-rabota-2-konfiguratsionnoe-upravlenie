import re

from .config import VERSION


def normalize(value):
    if not re.fullmatch(VERSION, value, re.ASCII):
        raise ValueError(f"неподдерживаемая версия {value!r}")
    core, sep, suffix = value.lower().partition("-")
    parts = [int(x) for x in core.split(".")]
    major, minor, patch, revision = (parts + [0] * 3)[:4]
    tail = f".{revision}" if revision else ""
    return f"{major}.{minor}.{patch}{tail}{sep}{suffix}"


def key(version):
    core, _, pre = normalize(version).partition("-")
    numbers = tuple(map(int, core.split(".")))
    suffix = tuple((0, int(x)) if x.isdigit() else (1, x)
                   for x in pre.split("."))
    return (numbers + (0,))[:4], not pre, suffix


def bounds(spec):
    spec = spec.strip()
    if not spec or spec[0] not in "[(":
        return spec, True, "", False
    if spec[-1] not in ")]":
        raise ValueError(f"неверный диапазон {spec}")
    low, sep, high = spec[1:-1].partition(",")
    if not sep and spec.startswith("[") and spec.endswith("]"):
        return low.strip(), True, low.strip(), True
    if not sep:
        raise ValueError(f"неверный диапазон {spec}")
    return low.strip(), spec[0] == "[", high.strip(), spec[-1] == "]"


def outside(current, limit, inclusive, lower):
    if limit is None:
        return False
    if current == limit:
        return not inclusive
    return current < limit if lower else current > limit


def choose(spec, versions):
    low, left, high, right = bounds(spec)
    lower = key(low) if low else None
    upper = key(high) if high else None
    for value in sorted(versions, key=key):
        if "-" in value and "-" not in spec:
            continue
        current = key(value)
        if outside(current, lower, left, True):
            continue
        if outside(current, upper, right, False):
            continue
        return normalize(value)
    raise ValueError(f"нет версии в диапазоне {spec}")
