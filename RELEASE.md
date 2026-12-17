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

- При пуше тега `v*` workflow `.github/workflows/release.yml` собирает jar
  (JDK 8 + Gradle 2.7, т.к. ForgeGradle 1.2 не работает с Gradle 5.6.4)
  и прикрепляет его к GitHub Release.
- В песочнице Arena Java нет, поэтому jar здесь не собирается — только на GitHub Actions
  или локально на машине с JDK 8.

## История

- `v1` — распакованные исходники из `src.zip` (854 Java-файла, ресурсы), новая схема с v1.
