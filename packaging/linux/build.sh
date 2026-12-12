#!/bin/bash
# Builds .deb and .rpm packages for Legacy of Wizards using fpm.
# Usage: packaging/linux/build.sh <version> <output-dir>
set -euo pipefail

VERSION="${1:?version required}"
OUT_DIR="${2:?output dir required}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
STAGE_DIR="$(mktemp -d)"

mkdir -p "$STAGE_DIR/usr/share/legacyofwizards"
mkdir -p "$STAGE_DIR/usr/share/legacyofwizards/mentesek"
mkdir -p "$STAGE_DIR/usr/bin"
mkdir -p "$STAGE_DIR/usr/share/applications"

cp "$ROOT_DIR/legacy_of_wizards.py" "$STAGE_DIR/usr/share/legacyofwizards/"
cp -r "$ROOT_DIR/kepek" "$STAGE_DIR/usr/share/legacyofwizards/"
cp "$ROOT_DIR/packaging/linux/legacyofwizards" "$STAGE_DIR/usr/bin/legacyofwizards"
chmod 755 "$STAGE_DIR/usr/bin/legacyofwizards"
cp "$ROOT_DIR/packaging/linux/legacyofwizards.desktop" "$STAGE_DIR/usr/share/applications/"

mkdir -p "$OUT_DIR"

fpm -s dir -t deb \
  -n legacyofwizards -v "$VERSION" \
  --description "Legacy of Wizards - a magic-school life-simulation game (in development)" \
  --url "https://github.com/HurricaneDevelopment/LegacyOfWizards" \
  --license MIT \
  --maintainer "HurricaneDevelopment" \
  --depends python3 --depends python3-tk \
  -C "$STAGE_DIR" \
  -p "$OUT_DIR/legacyofwizards_${VERSION}_amd64.deb" \
  usr

fpm -s dir -t rpm \
  -n legacyofwizards -v "$VERSION" \
  --description "Legacy of Wizards - a magic-school life-simulation game (in development)" \
  --url "https://github.com/HurricaneDevelopment/LegacyOfWizards" \
  --license MIT \
  --maintainer "HurricaneDevelopment" \
  --depends python3 --depends python3-tkinter \
  -C "$STAGE_DIR" \
  -p "$OUT_DIR/legacyofwizards-${VERSION}-1.x86_64.rpm" \
  usr

rm -rf "$STAGE_DIR"
