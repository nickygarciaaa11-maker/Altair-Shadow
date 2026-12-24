#!/usr/bin/env bash
set -euo pipefail
[[ "$TAG" =~ ^v[0-9]+\.[0-9]+(\.[0-9]+)?$ ]]
grep -Fq "const current74='${TAG#v}'" entrega/web.html
unzip -p Altair.apk assets/releases.js > android-version.js
grep -Fq "const current74='${TAG#v}'" android-version.js
base64 -d entrega/web.sig > signature.bin
{ printf 'Altair-Web/1\n%s\n' "$TAG"; cat entrega/web.html; } | openssl dgst -sha256 -verify altair.pem -signature signature.bin
