#!/usr/bin/env bash
# Run from the repository root. CocoaPods resolves LICENSE relative to the ZIP root.
set -euo pipefail

output=${1:?Expected output ZIP path}
framework=dalma-qr-core/build/XCFrameworks/release/DalmaQR.xcframework
test -s LICENSE
test -s "$framework/Info.plist"

mkdir -p "$(dirname "$output")"
tmp=$(mktemp -d "$(pwd)/build-ios-archive.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
archive="$tmp/DalmaQR.xcframework.zip"

(
    cd "$(dirname "$framework")"
    zip -qry "$archive" DalmaQR.xcframework
)
zip -q "$archive" LICENSE
unzip -tq "$archive"
unzip -p "$archive" LICENSE | cmp - LICENSE
unzip -p "$archive" DalmaQR.xcframework/Info.plist | cmp - "$framework/Info.plist"
mv "$archive" "$output"
