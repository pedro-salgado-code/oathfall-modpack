#!/bin/bash
# pack.sh <config folder of a version, already unpacked>: makes the zip for a server that runs exactly that version.
set -e; cd "$(dirname "$0")"; V=$(realpath "$1"); T=$(mktemp -d); Z=$(mktemp -d); mkdir -p "$Z/mods" "$Z/config"
cp mods/*.jar "$Z/mods"; cp -r config/. "$Z/config"; cp -r "$V" "$T/config"; python3 merge.py "$T/config"
(cd "$T/config" && find . -type f) | while read -r f; do cmp -s "$T/config/$f" "$V/$f" || { mkdir -p "$Z/config/$(dirname "$f")"; cp "$T/config/$f" "$Z/config/$f"; }; done
rm -f oathfall-elements-server.zip; (cd "$Z" && zip -qr "$OLDPWD/oathfall-elements-server.zip" .); rm -rf "$T" "$Z"
