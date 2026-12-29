#!/bin/bash
# Produces out/BloodyTab-VERSION.dmg, ready to download: builds, tests, signs, has Apple check it and verifies the result.
# Just once beforehand: xcrun notarytool store-credentials bloodyapps --team-id QLLM6PFHH4
set -e
cd "$(dirname "$0")"; source env.sh
profile=bloodyapps; v=$(cat VERSION); app=out/BloodyTab.app; dmg="out/BloodyTab-$v.dmg"
blood test | tail -1
./build.sh
[ "$(lipo -archs $app/Contents/MacOS/bloodytab)" = arm64 ]

notarize() { # Apple checks it; this waits for the result.
  xcrun notarytool submit "$1" --keychain-profile "$profile" --wait | tee out/notarization.txt
  grep -q "status: Accepted" out/notarization.txt || { xcrun notarytool log "$(awk '/id:/{print $2; exit}' out/notarization.txt)" --keychain-profile "$profile"; exit 1; }
}
has_profile=1; xcrun notarytool history --keychain-profile "$profile" >/dev/null 2>&1 || has_profile=0
if [ $has_profile = 1 ]; then
  ditto -c -k --keepParent $app out/BloodyTab.zip; notarize out/BloodyTab.zip; xcrun stapler staple $app
else dmg="out/BloodyTab-$v-NOT-NOTARIZED.dmg"; fi

# dmgbuild lays out the installer window without opening the Finder. Outside the project: Blood reads everything in it.
tools="${TMPDIR:-/tmp}/bloodytab-tools"
[ -x "$tools/bin/dmgbuild" ] || { python3 -m venv "$tools"; "$tools/bin/pip" -q install dmgbuild==2.0.0; }
rm -f "$dmg"; "$tools/bin/dmgbuild" -s installer/settings.py -D app=$app BloodyTab "$dmg"
codesign --force --timestamp --sign "$(security find-identity -v -p codesigning | awk '/Developer ID Application/{print $2; exit}')" "$dmg"
if [ $has_profile = 1 ]; then
  notarize "$dmg"; xcrun stapler staple "$dmg"
  spctl -a -vv $app; spctl -a -vv -t open --context context:primary-signature "$dmg"
  echo "READY: $dmg"
else echo "Apple's check is MISSING: no credentials saved as '${profile}'. ${dmg} is not fit for publishing."; fi
ls -l "$dmg"; shasum -a 256 "$dmg"
