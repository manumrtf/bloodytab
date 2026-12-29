#!/bin/bash
# Builds out/BloodyTab.app. It is signed with the Developer ID so that macOS remembers its permissions between versions.
set -e
cd "$(dirname "$0")"; source env.sh
version=$(cat VERSION)
app="out/BloodyTab.app"; mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
blood build --release bloodytab.main -o out/bloodytab
cp out/bloodytab "$app/Contents/MacOS/bloodytab"
cp icon/BloodyTab.icns "$app/Contents/Resources/"
cat > "$app/Contents/Info.plist" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleIdentifier</key><string>com.webgres.bloodytab</string>
  <key>CFBundleName</key><string>BloodyTab</string>
  <key>CFBundleExecutable</key><string>bloodytab</string>
  <key>CFBundleIconFile</key><string>BloodyTab</string>
  <key>CFBundleDevelopmentRegion</key><string>en</string>
  <key>CFBundleLocalizations</key><array><string>en</string><string>es</string></array>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>$version</string>
  <key>CFBundleVersion</key><string>$version</string>
  <key>NSHumanReadableCopyright</key><string>© 2026 Webgres</string>
  <key>LSMinimumSystemVersion</key><string>15.0</string>
  <key>LSUIElement</key><true/>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
P
identity=$(security find-identity -v -p codesigning | awk '/Developer ID Application/{print $2; exit}')
# With the hardened runtime and Apple's timestamp, both required for notarisation.
codesign --force --options runtime --timestamp --sign "${identity:--}" --identifier com.webgres.bloodytab "$app"
codesign --verify --strict "$app"
du -sh "$app"
