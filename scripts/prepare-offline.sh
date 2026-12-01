#!/usr/bin/env bash
set -euo pipefail
kit="${1:?Diretorio do kit obrigatorio}"
app="$kit/app/tronsoftos"
images="$kit/images"
mkdir -p "$images"
[ -f "$app/scripts/offline-support.sh" ] || { echo 'TronSoftOS empacotado nao suporta instalacao offline.' >&2; exit 2; }
if [ -n "${FIREBIRD_ASSETS_DIR:-}" ]; then
  destination="$app/apps/tronfire/docker/firebird25"
  mkdir -p "$destination"
  for file in FirebirdCS-2.5.9.27139-0.amd64.tar.gz template.fdb; do
    [ -s "$FIREBIRD_ASSETS_DIR/$file" ] || { echo "Arquivo local Firebird ausente: $file" >&2; exit 2; }
    install -m 0644 "$FIREBIRD_ASSETS_DIR/$file" "$destination/$file"
  done
fi

export FIREBIRD_PACKAGE_URL="${FIREBIRD_PACKAGE_URL:-https://tronsoft.bitrix24.com.br/~qQVae}"
export FIREBIRD_TEMPLATE_URL="${FIREBIRD_TEMPLATE_URL:-https://tronsoft.bitrix24.com.br/~wUw0m}"
bash "$app/apps/tronfire/scripts/install-assets.sh"
(
  cd "$app/apps/tronfire/docker/firebird25"
  sha256sum FirebirdCS-2.5.9.27139-0.amd64.tar.gz template.fdb
) > "$kit/FIREBIRD_ASSETS.sha256"

# Build somente na maquina de geracao, nunca na instalacao offline.
docker build --tag tronfire-backend:latest --file "$app/apps/tronfire/backend/Dockerfile" "$app/apps/tronfire"
docker build --tag tronfire-worker:latest --file "$app/apps/tronfire/worker/Dockerfile" "$app/apps/tronfire"
docker pull postgres:16-alpine
docker pull redis:7-alpine
docker image inspect tronfire-backend:latest tronfire-worker:latest postgres:16-alpine redis:7-alpine > "$images/manifest.json"
docker save tronfire-backend:latest tronfire-worker:latest postgres:16-alpine redis:7-alpine | gzip -1 > "$images/tronfire-images.tar.gz"
if [ "${INCLUDE_APPLICATION_IMAGES:-false}" = true ]; then
  root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
  mapfile -t app_images < <(grep -Ev '^[[:space:]]*(#|$)' "$root/config/application-images.txt")
  for image in "${app_images[@]}"; do docker pull "$image"; done
  docker image inspect "${app_images[@]}" > "$images/application-manifest.json"
  docker save "${app_images[@]}" | gzip -1 > "$images/troncomanda-images.tar.gz"
  cp "$root/config/application-images.txt" "$images/application-images.txt"
fi
(
  cd "$kit/packages"
  dpkg-scanpackages --multiversion . /dev/null > Packages
  gzip -c Packages > Packages.gz
)
printf 'core-only\n' > "$kit/OFFLINE"
