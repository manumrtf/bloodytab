#!/bin/bash
# check.sh [list | open PICTURE.png | keys | soak | thumbnails | window FOLDER | settings FOLDER | act]: tests against the Mac, without pressing keys.
set -e
cd "$(dirname "$0")"; source env.sh
[ -x out/check ] && [ -z "$(find . -maxdepth 1 -name "*.blood" -newer out/check)" ] || blood build --release bloodytab.check.main -o out/check
if [ "$1" = act ]; then
  app=out/GuineaPig.app; mkdir -p $app/Contents/MacOS
  [ $app/Contents/MacOS/guineapig -nt guineapig.blood ] || blood build --release bloodytab.guineapig.main -o $app/Contents/MacOS/guineapig
  echo '<?xml version="1.0"?><plist version="1.0"><dict><key>CFBundleIdentifier</key><string>local.guineapig</string><key>CFBundleName</key><string>GuineaPig</string><key>CFBundleExecutable</key><string>guineapig</string></dict></plist>' > $app/Contents/Info.plist
  codesign -f -s - $app 2>/dev/null
  open -n $app --args /tmp/bloodytab-state; sleep 1; pid=$(pgrep -n -x guineapig)
  trap 'kill $pid 2>/dev/null || true; rm -f /tmp/bloodytab-state' EXIT
  out/check act /tmp/bloodytab-state "$pid"
else out/check "${@:-list}"; fi
