# Сопоставление с NuGet

Проверка выполнена с .NET SDK 8.0.428 для net8.0. Каждый проект содержит
один PackageReference версии 8.0.0. Во всех строках таблицы опущен общий
префикс Microsoft.Extensions. Символ → обозначает следующий шаг.

| Проект | Порядок DFS | Сообщения об установке в dotnet restore |
| --- | --- | --- |
| Configuration | Primitives → Configuration.Abstractions → Configuration | Configuration → Configuration.Abstractions → Primitives |
| Configuration.Binder | Primitives → Configuration.Abstractions → Configuration.Binder | Configuration.Abstractions → Primitives → Configuration.Binder |
| Options | DependencyInjection.Abstractions → Primitives → Options | Options → DependencyInjection.Abstractions → Primitives |

Обход завершает вершину, когда обработаны все её дочерние вершины.
Поэтому каждая зависимость выводится один раз до пакета, которому нужна.
При цикле это условие невыполнимо. Программа показывает замкнутый путь.

Для каждого запуска restore использовался отдельный пустой каталог пакетов.
В третьем столбце записан фактический порядок сообщений «Установлено».
NuGet может извлекать пакеты параллельно. Время завершения извлечения
не задаёт топологический порядок и может измениться при повторном запуске.

## Как повторить сравнение

Создайте отдельный проект Demo для каждого из трёх имён. Например, для Configuration

    dotnet new classlib -n Demo -f net8.0 --no-restore
    cd Demo
    dotnet add package Microsoft.Extensions.Configuration --version 8.0.0 --no-restore
    dotnet restore --packages ./packages --verbosity normal
    dotnet list package --include-transitive
    dotnet nuget why Demo.csproj Microsoft.Extensions.Primitives

В контрольном запуске SDK не смог прочитать сетевой индекс. Поэтому для
restore дополнительно указаны --source ../offline и -p:NuGetAudit=false.
В каталоге offline находились официальные файлы .nupkg версии 8.0.0
для трёх корней, Primitives, Configuration.Abstractions и
DependencyInjection.Abstractions. Анализатор отдельно читал метаданные
с api.nuget.org. Он не использует файлы SDK для построения графа.

## Сравнение графов

Для проверки прочитаны все ключи раздела targets/net8.0 файла project.assets.json
и поля dependencies каждого ключа. Для каждого проекта совпали имена, версии
и множества исходящих рёбер. Все вершины в этих примерах имеют версию 8.0.0.

| Пакет | Узлы | Рёбра | Что показывает dotnet nuget why |
| --- | ---: | ---: | --- |
| [Configuration](examples/nuget/Configuration.sdk.txt) | 3 | 3 | Два пути к Primitives, напрямую и через Configuration.Abstractions |
| [Configuration.Binder](examples/nuget/Configuration.Binder.sdk.txt) | 3 | 2 | Один путь к Primitives через Configuration.Abstractions |
| [Options](examples/nuget/Options.sdk.txt) | 3 | 2 | Две независимые зависимости, для каждой выполнен отдельный запрос |

Команда dotnet list package --include-transitive делит пакеты на прямые
и транзитивные относительно проекта Demo. Его единственная прямая ссылка
становится корнем нашего графа. Сам проект Demo на диаграмму не попадает.

Команда dotnet nuget why выводит пути только к указанному пакету.
Для Options второй запрос был выполнен для Microsoft.Extensions.DependencyInjection.Abstractions.
В дереве Configuration штатная команда дважды показывает Primitives.
В SVG один узел имеет две входящие стрелки. В ASCII повтор обозначен [ref].
Набор связей совпадает, различается способ представления.

Для более сложных проектов совпадение не гарантируется. Анализатор выбирает
минимальную допустимую версию отдельно для каждого ребра. У NuGet есть
правила разрешения конфликтов на уровне проекта. Объединение требований
к разным версиям и все правила совместимости платформ здесь не реализованы.
