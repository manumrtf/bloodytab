#!/bin/bash
# compare.sh EXTRA_WINDOWS TIMES "ORDER": each app on its own, freshly opened and with the same windows.
cd "$(dirname "$0")/.."; extra=$1; times=$2
quit_app() { osascript -e "tell application id \"$1\" to quit" >/dev/null 2>&1; for i in 1 2 3 4 5 6 7 8; do pgrep -x $2 >/dev/null || return 0; sleep .5; done; pkill -x $2; sleep .5; }
finish() { [ -n "$windows_pid" ] && kill $windows_pid 2>/dev/null; quit_app com.lwouis.alt-tab-macos AltTab; pgrep -x bloodytab >/dev/null || open -g /Applications/BloodyTab.app; }
trap finish EXIT
[ $extra -gt 0 ] && { out/test_windows $extra & windows_pid=$!; sleep 3; }
for app in $3; do
  quit_app com.lwouis.alt-tab-macos AltTab; quit_app com.webgres.bloodytab bloodytab; open -g -a $app; sleep 9
  [ $app = BloodyTab ] && p=bloodytab || p=AltTab
  echo "== $app with $(out/check list 2>&1 | grep -c '^YES') windows"; out/meter auto $p $times
  footprint $(pgrep -x $p) 2>/dev/null | sed -n 6,12p
done
