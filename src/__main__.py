from .config import arguments
from .nuget import NuGet


def main():
    args = arguments()
    feed = NuGet(args.repo, args.framework)
    for name, spec in feed.direct(feed.package(args.package, args.version)):
        print(name, spec)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Ошибка: {error}")
