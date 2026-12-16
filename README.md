# Практическая работа 2 конфигурационное управление

Мельников Г.Д., УНБО-04-25 · Вариант № 21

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
