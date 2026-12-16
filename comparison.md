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
