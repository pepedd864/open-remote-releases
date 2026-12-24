#!/bin/bash
# Sign with the release key for Android 13+ and the previous key for Android 7-12.
# The rotation proof lets installed copies accept the new key. It holds public
# certificates only and is also embedded in every signed APK.
set -euo pipefail
: "${ANDROID_RELEASE_P12_BASE64:?Missing release key}" "${ANDROID_RELEASE_PASSWORD:?Missing release key password}"
: "${ANDROID_PREVIOUS_KEYSTORE_BASE64:?Missing previous key}"
input=${1:?Missing input APK}
output=${2:?Missing output APK}
previous=0eba4031619fc869d28bb9a9586705776a5f53a4efc2c317014020fd72e14400
release=58024932572686ad38445ed19eaf005b5f66850b414976ab88ad25a0c51513b7
signer="${ANDROID_HOME:?Missing Android SDK}/build-tools/36.0.0/apksigner"
lineage="$(cd "$(dirname "$0")" && pwd)/android-lineage.bin"
umask 077
dir=$(mktemp -d "$RUNNER_TEMP/sign.XXXXXX")
trap 'rm -rf "$dir"' EXIT
decode() { python3 -c 'import base64,sys; sys.stdout.buffer.write(base64.b64decode(sys.stdin.read(), validate=True))'; }
printf %s "$ANDROID_RELEASE_P12_BASE64" | decode > "$dir/release.p12"
printf %s "$ANDROID_PREVIOUS_KEYSTORE_BASE64" | decode > "$dir/previous.keystore"
# The previous key is an Android debug key, whose password is always "android".
"$signer" sign --v4-signing-enabled false --lineage "$lineage" \
  --ks "$dir/previous.keystore" --ks-key-alias androiddebugkey --ks-pass pass:android \
  --next-signer --ks "$dir/release.p12" --ks-key-alias openremote --ks-pass env:ANDROID_RELEASE_PASSWORD \
  --out "$dir/signed.apk" "$input"
certs=$("$signer" verify --print-certs "$dir/signed.apk" | sed -n '/^Signer.*certificate SHA-256 digest:/p' | sort)
expected="Signer (minSdkVersion=24, maxSdkVersion=32) certificate SHA-256 digest: $previous
Signer (minSdkVersion=33, maxSdkVersion=2147483647) certificate SHA-256 digest: $release"
[[ "$certs" == "$expected" ]] || { printf 'Unexpected signing certificates:\n%s\n' "$certs" >&2; exit 1; }
install -m 644 "$dir/signed.apk" "$output"
