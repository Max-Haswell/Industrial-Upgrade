#!/usr/bin/env bash
# Версионирование Industrial Upgrade: схема v1, v2, v3... (один коммит = +1).
# Использование:
#   ./scripts/bump_and_release.sh [N] [--no-release]
#   N — на сколько увеличить версию (по умолчанию 1).
# Что делает:
#   1. Читает текущую версию из build.gradle.
#   2. Прибавляет N, обновляет build.gradle, Constants.java, version.txt.
#   3. Коммитит, пушит в текущую ветку, ставит тег v<N> и создаёт GitHub Release.
#   Сборка jar происходит в GitHub Actions (.github/workflows/release.yml) по тегу v*.
set -euo pipefail

INCREMENT="${1:-1}"
NO_RELEASE=0
if [[ "${1:-}" == "--no-release" ]]; then INCREMENT=1; NO_RELEASE=1; fi
if [[ "${2:-}" == "--no-release" ]]; then NO_RELEASE=1; fi

BRANCH="$(git branch --show-current)"
CURRENT="$(grep -E '^version = ' build.gradle | sed -E 's/version = "([0-9]+)"/\1/')"
NEXT=$((CURRENT + INCREMENT))
TAG="v${NEXT}"

echo "Текущая версия: ${CURRENT} -> ${NEXT} (тег ${TAG}, ветка ${BRANCH})"

sed -i -E "s/^version = \"[0-9]+\"/version = \"${NEXT}\"/" build.gradle
sed -i -E "s/MOD_VERSION = \"v?[0-9]+\"/MOD_VERSION = \"v${NEXT}\"/" src/main/java/com/denfop/Constants.java
sed -i -E "s/^Version:[0-9]+/Version:${NEXT}/" version.txt

git add build.gradle src/main/java/com/denfop/Constants.java version.txt
git commit -m "Bump version to ${NEXT} (${TAG})"
git push origin "${BRANCH}"

if [[ "${NO_RELEASE}" -eq 0 ]]; then
  git tag -a "${TAG}" -m "Release ${TAG}"
  git push origin "${TAG}"
  gh release create "${TAG}" --title "Industrial Upgrade ${TAG}" \
    --notes "Релиз ${TAG}. Исходная ветка v2.5.21 сохранена как база; новая схема версионирования начинается с v1. Jar собирается автоматически в GitHub Actions." \
    --target "${BRANCH}" || echo "Релиз ${TAG} уже существует — пропускаю создание."
  echo "Готово: ${TAG} опубликован. Сборка jar запустится в Actions."
else
  echo "Готово: версия ${NEXT} закоммичена и запушена (без тега/релиза)."
fi
