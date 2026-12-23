#!/usr/bin/env bash
set -euo pipefail
cert=$(apksigner verify --print-certs "$1") || { echo "No se pudo verificar la firma" >&2; exit 1; }
echo "$cert" >&2
if ! grep -Fiq '41625a9597d361de984c219a2d1d1738c6777cb44da9b8d633980cdcb8eb6c29' <<<"$cert"; then
  echo "Certificado no coincide" >&2; exit 1
fi
info=$(aapt dump badging "$1") || { echo "No se pudo leer el manifiesto" >&2; exit 1; }
line=$(grep -m1 '^package:' <<<"$info")
echo "$line" >&2
name=$(sed -n "s/^package: name='\([^']*\)'.*/\1/p" <<<"$line")
code=$(sed -n "s/.*versionCode='\([^']*\)'.*/\1/p" <<<"$line")
version=$(sed -n "s/.*versionName='\([^']*\)'.*/\1/p" <<<"$line")
[[ "$name" == app.altair.nicky.plus5 && "$code" =~ ^[1-9][0-9]*$ && "$version" =~ ^[0-9]+\.[0-9]+(\.[0-9]+)?$ ]]
echo "TAG=v$version"
echo "CODE=$code"
