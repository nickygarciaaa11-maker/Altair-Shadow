#!/usr/bin/env bash
set -euo pipefail
cert=$(apksigner verify --print-certs "$1")
grep -Fxq 'Signer #1 certificate SHA-256 digest: 41625a9597d361de984c219a2d1d1738c6777cb44da9b8d633980cdcb8eb6c29' <<<"$cert"
info=$(aapt dump badging "$1")
line=$(head -1 <<<"$info")
[[ "$line" == "package: name='app.altair.nicky.plus5' "* ]]
code=$(cut -d"'" -f4 <<<"$line")
version=$(cut -d"'" -f6 <<<"$line")
[[ "$code" =~ ^[1-9][0-9]*$ && "$version" =~ ^[0-9]+\.[0-9]+(\.[0-9]+)?$ ]]
echo "TAG=v$version"
echo "CODE=$code"
