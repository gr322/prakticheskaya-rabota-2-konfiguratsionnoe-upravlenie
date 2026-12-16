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
