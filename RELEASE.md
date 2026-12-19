# Релизы Industrial Upgrade

## Схема версионирования

- Ветка `v2.5.21` — исходная база, не трогается.
- Новая схема начинается с **v1** (не v1.0.0): теги `v1`, `v2`, `v3`, ...
- **Один коммит = +1 к версии.** Если в одном заходе несколько коммитов — версия растёт на их число.
- Версия хранится в трёх файлах и должна совпадать с тегом:
  - `build.gradle` → `version = "N"`
  - `src/main/java/com/denfop/Constants.java` → `MOD_VERSION = "N"`
  - `version.txt` → `Version:N`

## Как публикуется релиз

Вручную (локально или в Arena):

```bash
./scripts/bump_and_release.sh       # +1, коммит, пуш, тег, GitHub Release
./scripts/bump_and_release.sh 2     # +2
./scripts/bump_and_release.sh --no-release  # только бамп версии без тега
```

Автоматически на GitHub:

- На каждый тег workflow `.github/workflows/release.yml` собирает два файла:
  `IndustrialUpgrade-vN-client.jar` (без обязательной зависимости EventHelper) и
  `Industrial.Upgrade-vN-server.jar` (в `mcmod.info` задано `required-after:EventHelper`).
  Оба файла прикрепляются к одному GitHub Release для версии N.
- EventHelper — серверная библиотека для Bukkit/приват-плагинов. Серверная сборка подключает
  совместимость через reflection: Forge-события ломания блоков проверяются EventHelper, если он
  установлен; клиентская сборка не содержит жёсткой зависимости от его классов.
- В песочнице Arena Java нет, поэтому jar здесь не собирается — только на GitHub Actions
  или локально на машине с JDK 8.

## История

- `v1` — распакованные исходники из `src.zip` (854 Java-файла, ресурсы), новая схема с v1.
