import json
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

from .config import valid_name
from .versions import choose, normalize


LIMIT = 8 * 1024 * 1024
TIMEOUT = 25


def fetch(url):
    try:
        return download(url)
    except HTTPError:
        raise
    except OSError:
        return download(url)


def download(url):
    if not url.startswith(("https://", "http://")):
        raise ValueError("нужен источник HTTP(S)")
    request = Request(url, headers={"User-Agent": "StudyGraph/1.0"})
    with urlopen(request, timeout=TIMEOUT) as response:
        data = response.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("слишком большой ответ сервера")
    return data


def endpoint(url):
    if not url.rstrip("/").endswith(".json"):
        return url.rstrip("/")
    index = json.loads(fetch(url))
    for item in index["resources"]:
        if str(item["@type"]).startswith("PackageBaseAddress/"):
            return item["@id"].rstrip("/")
    raise ValueError("в индексе отсутствует PackageBaseAddress")


def target(name):
    name = name.lower().replace(".netstandard", "netstandard")
    return name.replace(".netcoreapp", "netcoreapp")


def group_for(deps, framework):
    groups = {target(g.get("targetFramework", "")): g
              for g in deps.findall("{*}group")}
    if not groups:
        return deps
    order = [target(framework)]
    if re.fullmatch(r"net[5-9]\d*\.0|net[1-9]\d+\.0", framework):
        major = int(framework[3:-2])
        order.extend(f"net{i}.0" for i in range(major - 1, 4, -1))
        order.extend(["netcoreapp3.1", "netstandard2.1", "netstandard2.0"])
    for name in order + [""]:
        if name in groups:
            return groups[name]
    raise ValueError(f"нет совместимой группы для {framework}")


def dependencies(xml, framework):
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as error:
        raise ValueError(f"ошибка XML: {error}") from error
    metadata = root.find("{*}metadata")
    if metadata is None:
        raise ValueError("нет metadata в nuspec")
    deps = metadata.find("{*}dependencies")
    if deps is None:
        return []
    result = []
    for item in group_for(deps, framework).findall("{*}dependency"):
        name = item.get("id", "")
        if not valid_name(name):
            raise ValueError(f"неверный id зависимости {name!r}")
        result.append((name, item.get("version", "")))
    return result


class NuGet:
    def __init__(self, repo, framework):
        self.base = endpoint(repo)
        self.framework = framework
        self.cache = {}
        self.names = {}

    def package(self, name, version):
        label = self.names.setdefault(name.lower(), name)
        return f"{label}@{normalize(version)}"

    def resolve(self, name, spec):
        slug = name.lower()
        if slug not in self.cache:
            url = f"{self.base}/{slug}/index.json"
            self.cache[slug] = json.loads(fetch(url))["versions"]
        return self.package(name, choose(spec, self.cache[slug]))

    def direct(self, node):
        name, version = node.lower().split("@")
        xml = fetch(f"{self.base}/{name}/{version}/{name}.nuspec")
        return dependencies(xml, self.framework)

    def children(self, node):
        return [self.resolve(*pair) for pair in self.direct(node)]
