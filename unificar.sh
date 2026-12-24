#!/usr/bin/env bash
# Ejecutar en una copia del repositorio público de distribución.
set -euo pipefail
apk=$(realpath "${1:?APK firmada}")
web=$(realpath "${2:?index.html compilado}")
vault=$(realpath "${3:?archivo de firma fuera del repositorio}")
password=$(realpath "${4:?archivo de contraseña fuera del repositorio}")
cd "$(dirname "$0")"
repo=nickygarciaaa11-maker/Altair-Shadow
info=$(bash verificar.sh "$apk")
tag=$(echo "$info"|sed -n 's/^TAG=//p')
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
base=$(gh api "repos/$repo/releases/latest" --jq .tag_name)
gh release download "$base" -R "$repo" -p Altair.apk -D "$temp"
old=$(bash verificar.sh "$temp/Altair.apk")
(( $(echo "$info"|sed -n 's/^CODE=//p') > $(echo "$old"|sed -n 's/^CODE=//p') ))
python3 firmar_web.py "$vault" "$password" "$temp/entrega" "$apk" "$web" "$tag"
cmp altair.pem "$temp/entrega/altair.pem"
python3 delta.py make "$temp/Altair.apk" "$apk" "$temp/entrega/patch.gz"
python3 delta.py apply "$temp/Altair.apk" "$temp/entrega/patch.gz" "$temp/test.apk"
cmp "$apk" "$temp/test.apk"
printf '%s\n' "$base" > "$temp/entrega/base.txt"
printf '%s\n' "${5:-Actualización para Android y web.}" > "$temp/entrega/notas.txt"
mkdir -p entrega
cp "$temp"/entrega/{patch.gz,sha256.txt,base.txt,notas.txt,web.html,web.sig} entrega/
git add -- entrega/{patch.gz,sha256.txt,base.txt,notas.txt,web.html,web.sig}
git commit -m "Altair Shadow $tag · Android y web" -- entrega
git push origin HEAD:main
