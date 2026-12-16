# Практическая работа 2 конфигурационное управление

Мельников Г.Д., УНБО-04-25 · Вариант № 21

Программа строит граф для конкретной версии пакета NuGet или локального
репозитория JSON. Стрелка идёт от пакета к его зависимости. Все сетевые
запросы, разбор XML и обход выполняются стандартной библиотекой Python.

## Быстрый запуск

Нужен Python 3.10 или новее. Из корня проекта запустите пример без интернета

    python3 -m src -p A -v 1 --test -r examples/diamond.json --ascii

Появятся graph.d2 и graph.svg. SVG открывается в браузере. В терминале
выводится дерево. Файл D2 можно также открыть в редакторе диаграмм D2.
В Windows замените python3 на py -3. В macOS и Linux доступен sh run.sh.

| Параметр | Назначение |
| --- | --- |
| -p, --package | Обязательное имя пакета или вершины |
| -v, --version | Обязательная версия корня, например 8.0.0 |
| -r, --repo | Индекс https://api.nuget.org/v3/index.json по умолчанию, базовый URL flat container или файл JSON |
| --test | Читать локальную модель вместо NuGet |
| --framework | Группа зависимостей, по умолчанию net8.0 |
| --ascii | Напечатать дерево. [ref] означает повтор, [cycle] означает обратное ребро |
| -o, --output | Основа путей D2 и SVG. По умолчанию graph. Существующие результаты заменяются |
| --no-open | Сохранить оба файла без запуска браузера |

## Проверка и сборка

Установка зависимостей не требуется. Проверка компиляции и запуск тестов

    python3 -m compileall -q src tests
    python3 -m unittest discover -s tests -v

Код возврата 0 означает успех, 1 означает ошибку данных или сети, 2 означает
ошибку параметров. Цикл в режиме визуализации отмечается красной стрелкой.
Результаты сохраняются и для графа с циклом.

## Этап 5. Примеры для net8.0

Каждый пример сопровождается схемой, описанием D2 и текстовым деревом.
[Сравнение с .NET SDK 8.0.428](comparison.md) содержит результаты проверки.

### Microsoft.Extensions.Configuration

    sh run.sh -p Microsoft.Extensions.Configuration -v 8.0.0 --ascii -o Configuration

![Configuration](examples/nuget/Configuration.svg)

[D2](examples/nuget/Configuration.d2) · [ASCII](examples/nuget/Configuration.txt) · [NuGet](examples/nuget/Configuration.sdk.txt)

### Microsoft.Extensions.Configuration.Binder

    sh run.sh -p Microsoft.Extensions.Configuration.Binder -v 8.0.0 --ascii -o Configuration.Binder

![Configuration.Binder](examples/nuget/Configuration.Binder.svg)

[D2](examples/nuget/Configuration.Binder.d2) · [ASCII](examples/nuget/Configuration.Binder.txt) · [NuGet](examples/nuget/Configuration.Binder.sdk.txt)

### Microsoft.Extensions.Options

    sh run.sh -p Microsoft.Extensions.Options -v 8.0.0 --ascii -o Options

![Options](examples/nuget/Options.svg)

[D2](examples/nuget/Options.d2) · [ASCII](examples/nuget/Options.txt) · [NuGet](examples/nuget/Options.sdk.txt)

## История разработки

В итоговой версии отключены отладочные режимы этапов 1, 2 и 4 по условию.
Для демонстрации соответствующей версии откройте нужный коммит через
историю Git. Например, для проверки порядка загрузки создайте отдельную
рабочую папку из коммита этапа 4 и выполняйте команды этого этапа в ней.

    git worktree add ../pr2-order d36b5f3
    cd ../pr2-order

## Этап 1. Параметры

В первом прототипе команда sh run.sh -p Example.Core -v 1.2.0 --ascii
показывает настройки в формате ключ=значение. Проверка ошибок из корня проекта

    sh run.sh -p "a b" -v 1
    sh run.sh -p A -v abc
    sh run.sh -p A -v 1 -r bad
    sh run.sh -p A -v 1 --test -r missing.json
    sh run.sh -p A -v 1 --ascii=no
    sh run.sh -p A -v 1 --test=yes

## Этап 2. Прямые зависимости

    sh run.sh -p Microsoft.Extensions.Configuration -v 8.0.0

В версии второго этапа программа находит PackageBaseAddress в индексе NuGet v3,
загружает XML указанной версии и выводит прямые зависимости для net8.0.

## Этап 3. Обход графа

В JSON каждому имени из заглавных латинских букв соответствует список соседей.
Укажите каждый пакет, включая листья с пустым списком. В тесте версия
проверяется как параметр, у каждого узла одна версия. Обход идёт по стеку
из заданного корня. Вершина в активном пути означает цикл, завершённая вершина
означает повторное использование. Недостижимый X в ромбе пропускается.

    sh run.sh --test -r examples/diamond.json -p A -v 1
    sh run.sh --test -r examples/cycle.json -p A -v 1
    sh run.sh --test -r examples/leaf.json -p A -v 1
    sh run.sh --test -r examples/self.json -p A -v 1

## Этап 4. Порядок загрузки

    sh run.sh --test -r examples/diamond.json -p A -v 1 --order
    sh run.sh --test -r examples/leaf.json -p A -v 1 --order
    sh run.sh --test -r examples/cycle.json -p A -v 1 --order

В четвёртом коммите режим --order выводит D, B, C, A для ромба и A для листа.
При цикле порядок не определён. См. [сравнение с NuGet](comparison.md).

## Основные функции

- config.py. arguments читает ключи, validate проверяет настройки, valid_name проверяет идентификаторы.
- nuget.py. download читает до 8 МиБ с тайм-аутом 25 секунд. fetch повторяет запрос один раз
  при сетевом сбое. endpoint находит хранилище.
  target приводит имя платформы к общему виду, group_for выбирает группу, dependencies разбирает XML.
  NuGet.package формирует ключ, direct получает прямые ссылки, resolve выбирает версию,
  children возвращает вершины соседей. Списки версий хранятся в памяти.
- versions.py. normalize приводит версию к форме NuGet, key задаёт порядок сравнения,
  bounds разбирает диапазон, outside проверяет границу, choose находит минимальную версию.
  Поддержаны обычные версии, точная запись в скобках и интервалы. Плавающие версии не поддержаны.
- graph.py. unique исключает повтор ключей, local проверяет JSON, build выбирает источник.
  Graph.visit выполняет DFS со стеком, load_order читает порядок завершения.
- render.py. ascii_tree и d2 формируют текст, svg собирает изображение из тех же рёбер.
  add создаёт элемент XML, box рисует вершину, arrow строит ориентированную связь.
- __main__.py. main запускает анализ, сохраняет результат и при необходимости открывает браузер.
