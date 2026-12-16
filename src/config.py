import argparse
import re
from pathlib import Path
from urllib.parse import urlsplit


DEFAULT = "https://api.nuget.org/v3/index.json"
NAME = r"[A-Za-z0-9_]+(?:[.-][A-Za-z0-9_]+)*"
VERSION = r"[0-9]+(?:\.[0-9]+){0,3}(?:-[\w-]+(?:\.[\w-]+)*)?"
MAX_ID = 100


def valid_name(value):
    return len(value) <= MAX_ID and re.fullmatch(NAME, value)


def validate(args):
    if not valid_name(args.package):
        raise ValueError("недопустимое имя пакета")
    if not re.fullmatch(VERSION, args.version, re.ASCII):
        raise ValueError("неверная версия пакета")
    if args.test:
        if not re.fullmatch("[A-Z]+", args.package):
            raise ValueError("для теста нужны заглавные латинские буквы")
        if not Path(args.repo).is_file():
            raise ValueError("файл репозитория не найден")
    else:
        address = urlsplit(args.repo)
        if address.scheme not in ("http", "https") or not address.hostname:
            raise ValueError("нужен URL HTTP или HTTPS")
        if address.port == 0 or re.search(r"\s", args.repo):
            raise ValueError("некорректный адрес репозитория")


def arguments(argv=None):
    cli = argparse.ArgumentParser(description="Граф NuGet", allow_abbrev=False)
    cli.add_argument("-p", "--package", required=True, help="имя пакета")
    cli.add_argument("-r", "--repo", default=DEFAULT, help="URL или JSON")
    cli.add_argument("-v", "--version", required=True, help="версия")
    cli.add_argument("--test", action="store_true", help="локальный граф")
    cli.add_argument("--ascii", action="store_true", help="дерево в терминале")
    cli.add_argument("--framework", default="net8.0", help="целевая платформа")
    cli.add_argument("--no-open", action="store_true", help="без браузера")
    cli.add_argument("-o", "--output", default="graph", help="основа имени")
    args = cli.parse_args(argv)
    try:
        validate(args)
    except ValueError as error:
        cli.error(str(error))
    return args
