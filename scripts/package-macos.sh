#!/bin/bash

set -euo pipefail

if [[ $# != 2 ]]; then
  printf 'Usage: %s OpenRemote.app output-directory\n' "$0" >&2
  exit 2
fi

app="${1%/}"
[[ ${app##*/} == OpenRemote.app && -x "$app/Contents/MacOS/OpenRemote" ]]
[[ -x "$app/Contents/MacOS/open-remote" ]]
lipo "$app/Contents/MacOS/OpenRemote" -verify_arch arm64
lipo "$app/Contents/MacOS/open-remote" -verify_arch arm64
codesign --verify --deep --strict "$app"

mkdir -p "$2"
output=$(cd "$2" && pwd)
workspace=$(mktemp -d "${TMPDIR:-/tmp}/openremote-package.XXXXXX")
trap 'rm -rf "$workspace"' EXIT
image_root="$workspace/image"
mkdir "$image_root"
ditto "$app" "$image_root/OpenRemote.app"
ln -s /Applications "$image_root/Applications"

dmg="$workspace/open-remote-macos-arm64.dmg"
zip="$workspace/open-remote-macos-arm64.zip"
hdiutil create -volname OpenRemote -fs HFS+ -format UDZO -srcfolder "$image_root" "$dmg"
hdiutil verify "$dmg"
ditto -c -k --norsrc --noextattr --noacl --keepParent "$image_root/OpenRemote.app" "$zip"
if zipinfo -1 "$zip" | grep -E '(^|/)(\._|__MACOSX/)' >&2; then
  echo 'Unexpected AppleDouble metadata in the update archive' >&2
  exit 1
fi
mv "$dmg" "$zip" "$output/"
