#!/bin/bash
# Only invoked for a manual release build. Never change the runner login keychain.
set -euo pipefail
: "${MACOS_CERT_P12_BASE64:?Missing macOS certificate}" "${MACOS_CERT_PASSWORD:?Missing P12 password}"
cert=${MACOS_CERT_SHA1:?Missing expected signing certificate SHA-1}
[[ "$cert" =~ ^[0-9a-fA-F]{40}$ ]]
cert=$(printf %s "$cert" | tr A-F a-f)
app=${1:?Missing application}
bundle=org.openremote.app
[[ $(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$app/Contents/Info.plist") == "$bundle" ]]
umask 077
dir=$(mktemp -d "$RUNNER_TEMP/sign.XXXXXX")
chain="$dir/ci.keychain-db"
trap 'security delete-keychain "$chain" >/dev/null 2>&1 || true; rm -rf "$dir"' EXIT
password=$(openssl rand -hex 32)
security create-keychain -p "$password" "$chain"
security unlock-keychain -p "$password" "$chain"
printf %s "$MACOS_CERT_P12_BASE64" | base64 -D > "$dir/cert.p12"
security import "$dir/cert.p12" -k "$chain" -P "$MACOS_CERT_PASSWORD" -T /usr/bin/codesign
security set-key-partition-list -S apple-tool:,apple:,codesign: -s -k "$password" "$chain" >/dev/null
security find-identity -p codesigning "$chain" | grep -i "$cert" >/dev/null
requirement="identifier \"$bundle\" and certificate leaf = H\"$cert\""
sign() { codesign --force --timestamp=none --keychain "$chain" --sign "$cert" "$@"; }
for component in "$app"/Contents/Frameworks/*.framework "$app"/Contents/Frameworks/*.dylib; do
  if [[ -e "$component" ]]; then sign "$component"; fi
done
sign "$app/Contents/MacOS/open-remote"
sign "$app/Contents/MacOS/org.openremote.app.awdl"
sign --requirements "=designated => $requirement" --entitlements source/apps/openremote/macos/Runner/Release.entitlements "$app"
codesign --verify --deep --strict --test-requirement="=$requirement" "$app"
