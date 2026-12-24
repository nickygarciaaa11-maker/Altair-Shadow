#!/usr/bin/env bash
set -euo pipefail
export GH_REPO=nickygarciaaa11-maker/Altair-Shadow
bash validar_web.sh
old=$(gh api "repos/$GH_REPO/releases" --paginate --jq '.[] | select(.draft==false and .prerelease==false) | .tag_name' | grep -E '^v[0-9]+\.[0-9]+(\.[0-9]+)?$' | sort -V | tail -1) || {
  list=$(gh api "repos/$GH_REPO/releases")
  [[ "$list" == '[]' ]] || exit 1
  old=''
}
if [[ "$old" != "$TAG" ]]; then
  [[ -z "$old" || "$(printf '%s\n' "$old" "$TAG" | sort -V | tail -1)" == "$TAG" ]] || exit 1
  if [[ -n "$old" ]];then
    mkdir prev
    gh release download "$old" -p Altair.apk -D prev
    prevcode=$(bash verificar.sh prev/Altair.apk | sed -n 's/^CODE=//p')
    ((CODE>prevcode))
  fi
  gh release create "$TAG" Altair.apk entrega/web.html entrega/web.sig --target "$GITHUB_SHA" --title "Altair Shadow ${TAG#v}" --notes-file entrega/notas.txt --latest
fi
mkdir comprobacion
gh release download "$TAG" -p Altair.apk -p web.html -p web.sig -D comprobacion
cmp entrega/web.html comprobacion/web.html
cmp entrega/web.sig comprobacion/web.sig
cmp Altair.apk comprobacion/Altair.apk
[[ "$(gh api "repos/$GH_REPO/releases/latest" --jq .tag_name)" == "$TAG" ]]

# Comprobar el enlace público sin credenciales.
curl -fLsS --retry 3 --max-time 180 "https://github.com/$GH_REPO/releases/latest/download/Altair.apk" -o comprobacion/publica.apk
cmp Altair.apk comprobacion/publica.apk

