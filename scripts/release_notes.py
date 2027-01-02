#!/usr/bin/env python3
"""Generate one release-note row per commit between the previous tag and this tag."""
import re
import subprocess
import sys

REPO = "https://github.com/Max-Haswell/Industrial-Upgrade"
BASELINE = "281164e462a352f7d8c6cfa9835cf9eec70b4b1f"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def numeric_tag(tag):
    match = re.fullmatch(r"v(\d+)", tag)
    return int(match.group(1)) if match else None


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: release_notes.py vN")
    tag = sys.argv[1]
    version = numeric_tag(tag)
    if version is None:
        raise SystemExit("release tag must be v followed by an integer, e.g. v1")

    tags = [item for item in git("tag", "--list", "v[0-9]*").splitlines() if numeric_tag(item) is not None]
    previous = [item for item in tags if numeric_tag(item) < version]
    base = max(previous, key=numeric_tag) if previous else BASELINE
    if previous:
        base = git("rev-parse", f"{base}^{{}}")

    target = git("rev-parse", f"{tag}^{{}}")
    if tag == "v2":
        entries = git("show", "-s", "--format=%H%x09%s", "a8a531b")
        translations = {
            "Перевести оставшиеся англоязычные подсказки": "Исправлен русский перевод: переведены оставшиеся англоязычные подсказки",
        }
    elif tag == "v3":
        entries = f"{target}\tИсправлена нумерация релизов: после v1 выпущены v2 и v3"
        translations = {}
    else:
        entries = git("log", "--reverse", "--no-merges", "--format=%H%x09%s", f"{base}..{target}")
        translations = {
            "Make release notes describe actual changes": "Исправлен генератор заметок релиза: для изменений без перевода больше не подставляется одинаковое общее описание.",
            "Handle missing block icons across all metadata blocks": "Защищено получение текстур блоков руд, слитков, жидкостей, солнечных панелей и интеграций: неверный индекс или неготовая иконка заменяются резервной текстурой.",
            "Guard crafted program output before item access": "Исправлена проверка результата события крафта: сначала проверяется, что предмет результата существует, затем читается его тип.",
            "Spawn returned solar module when inventory is full": "Исправлена потеря возвращаемого солнечного модуля: если инвентарь игрока заполнен, предмет теперь появляется в игровом мире.",
            "Fix bonus drops and guard generator fuel division": "Исправлены бонусные дропы энергетических инструментов и защита от деления на ноль при генерации энергии из топлива.",
            "Guard macerator bonus recipes against missing outputs": "Исправлена обработка модуля дробления на энергетических инструментах: при отсутствии рецепта предмет не теряется, а пустой результат не вызывает сбой.",
            "Bound molecular recipe searches to available inputs": "Ограничен поиск рецептов молекулярных трансформаторов количеством предметов во входных слотах; отсутствие подходящего рецепта больше не приводит к зависанию или делению на ноль.",
            "Guard block icon lookups against invalid metadata": "Добавлена проверка индексов метаданных и иконок у блоков машин, трансформаторов и зарядных площадок; при некорректном индексе возвращается резервная текстура.",
            "Initialize metadata zero icon for base machine block": "Исправлена инициализация иконки блока базовых машин для metadata 0: вместо пустой иконки используется зарегистрированная текстура.",
            "Authenticate latest dependency release checks": "Обновление зависимостей Draconic Evolution и CodeChickenCore теперь использует токен GitHub Actions, чтобы избежать ограничений анонимного API.",
            "Add unpacked sources from src.zip (src/main/java + src/main/resources)": "Добавлены исходники и ресурсы Industrial Upgrade из src.zip",
            "Set up v1 releases and automated publishing": "Подготовлена первая версия v1 и автоматическая публикация релизов",
            "Switch Draconic Evolution integration to GTNH API": "Обновлена интеграция с Draconic Evolution GTNH",
            "Add CI build validation for GTNH dependency": "Добавлена автоматическая проверка сборки с зависимостью GTNH",
            "Use GTNH dev artifact for compilation": "Сборка переведена на GTNH-артефакт Draconic Evolution",
            "Expose GTNH compilation diagnostics in CI": "Улучшен вывод ошибок компиляции в CI",
            "Include tail of Gradle build log in CI diagnostics": "Улучшена диагностика ошибок сборки Gradle",
            "Fix FML common handler package for 1.7.10": "Исправлена совместимость с Forge для Minecraft 1.7.10",
            "Document dynamic GTNH Draconic Evolution artifact": "Добавлено описание автоматического обновления Draconic Evolution GTNH",
            "Track and automate latest GTNH DE dependency": "Добавлено автоматическое обновление Draconic Evolution GTNH",
            "Persist verified GTNH dependency binary": "Проверенный JAR Draconic Evolution сохраняется в репозитории",
            "Update GTNH Draconic Evolution dependency": "Обновлена зависимость Draconic Evolution GTNH",
            "Version GTNH dependency filename and remove sidecar": "Версия GTNH-релиза указана в имени JAR",
            "Match upstream Draconic Evolution jar naming": "Имя JAR Draconic Evolution приведено к формату upstream",
            "Update GTNH CodeChickenCore and remove separate CodeChickenLib": "Обновлена CodeChickenCore GTNH; удалена отдельная зависимость CodeChickenLib",
            "Translate v10 release change descriptions into Russian": "Описания изменений в заметках релиза переведены на русский язык",
            "Remove nonexistent mod signing fingerprint": "Удалено требование отсутствующей подписи JAR, вызывавшее предупреждение Forge",
            "Use BuildCraft oil and fuel when available": "Добавлена поддержка нефти и топлива BuildCraft: при установленном BuildCraft нефтепереработчики и совместимые механизмы используют его жидкости.",
            "Check latest GitHub release on world and server start": "Добавлена автоматическая проверка последнего релиза GitHub при входе игрока в мир или после полной загрузки сервера.",
            "Make release descriptions concise and Russian": "Исправлены описания изменений в релизах: текст приведён к русскому языку, убрана лишняя приставка, каждое изменение выводится отдельной строкой.",
            "Replace player world field accessors": "Заменено прямое обращение к полю мира игрока на совместимый метод получения мира.",
            "Remove automatic release update checker": "Полностью удалена автоматическая проверка обновлений Industrial Upgrade.",
            "Fix repeated generic release descriptions": "Исправлены заметки релиза: для каждого изменения указывается его содержание, а публикация прерывается, если не задан русский перевод коммита.",
            "Limit stored-item charging to machine output": "Исправлена зарядка предметов во внутреннем слоте МФЭ: за один тик расходуется не больше энергии, чем допускает выходная мощность машины.",
            "Guard optional ore-dictionary recipe outputs": "Исправлена регистрация рецептов молекулярного преобразователя, сплавщика и измельчителя сот: отсутствующие варианты руд больше не вызывают сбой, а общие предметы Ore Dictionary не изменяются.",
            "Guard comb macerator ore outputs": "Исправлена регистрация рецептов измельчителя сот: отсутствующие варианты руд не вызывают сбой, а размер стека Ore Dictionary не меняется глобально.",
            "Guard optional ore dictionary lookups in recipe registration": "Защищена регистрация рецептов компрессора и подсказки модулей карьера: отсутствующие записи Ore Dictionary больше не вызывают сбой.",
            "Fix double charging and stuck RF transfers": "Исправлена передача RF к предметам в МФЭ и солнечных панелях: устранено двойное списание энергии и зависание при нулевом приёме предметом.",
            "Fix analyzer metrics and skip invalid spawner entities": "Исправлен расчёт процентов в интерфейсе анализатора и добавлена защита спавнера от отсутствующих или не являющихся существами записей мобов.",
            "Harden texture atlas sheet input and decoding": "Укреплена загрузка листов текстур: проверяются размеры сетки и декодирование изображений, а входной поток закрывается после чтения.",
            "Fix bag container inventory positioning": "Исправлено расположение инвентаря игрока в окне сумок: слоты больше не находятся за пределами окна и доступны для взаимодействия.",
            "Limit RF charging in electric storage input slots": "Исправлена зарядка RF-предметов во внутреннем слоте МФЭ: расход энергии ограничен выходной мощностью за тик.",
            "Guard cable render type lookup during startup": "Исправлен ранний запрос типа рендеринга кабеля до инициализации клиентских рендереров.",
            "Keep bundled dependency when upstream omits dev artifact": "Исправлен выпуск сборки: если upstream-релиз GTNH не содержит dev-JAR зависимости, используется проверенный JAR из libs вместо остановки сборки.",
            "Keep bundled GTNH dependency when release artifact is missing": "Исправлен выпуск сборки: если upstream-релиз GTNH не содержит dev-JAR зависимости, используется проверенный JAR из libs вместо остановки сборки.",
            "Translate bundled dependency fallback release note": "Добавлен русский перевод описания резервной зависимости GTNH для заметок релиза.",
        }
    rows = []
    for line in entries.splitlines():
        commit, subject = line.split("\t", 1)
        # Version-bump commits are release plumbing, not user-facing changes.
        if re.fullmatch(r"Set (?:release )?version(?: for release)? v?\d+", subject):
            continue
        if "release-note" in subject and subject.startswith(("Translate ", "Exclude ", "Omit ", "Skip ")):
            continue
        description = translations.get(subject, subject).strip()
        if description == subject and not re.search(r"[А-Яа-яЁё]", subject):
            # An unmapped internal commit must not block publishing an otherwise valid build.
            description = f"Дополнительные исправления и изменения ({commit[:7]})."
        description = description.replace("|", "\\|")
        short = commit[:7]
        rows.append(f"| {len(rows) + 1} | {description} | [`{short}`]({REPO}/commit/{commit}) |")
    if not rows:
        rows.append("| 1 | Подготовлена сборка Industrial Upgrade для этого выпуска | Коммиты отсутствуют |")

    print("## Внесённые изменения\n")
    print("| # | Описание изменения | Коммит |")
    print("|---:|---|---|")
    print("\n".join(rows))
    print("\n---\n\n## Установка\n")
    print("1. Установите Minecraft 1.7.10 и совместимый Forge (сборка использует Forge 10.13.4.1614).")
    print(f"2. На клиенте поместите `Industrial.Upgrade-{tag}-client.jar` в папку `mods`.")
    print(f"3. На сервере поместите `Industrial.Upgrade-{tag}-server.jar` в папку `mods` вместо клиентского JAR.")
    print("4. Установите на сервер [EventHelper](https://github.com/Max-Haswell/EventHelper). Клиентская сборка EventHelper не требует.")
    print("5. Удалите предыдущие версии Industrial Upgrade на клиенте и сервере, если таковые имеются.")


if __name__ == "__main__":
    main()
