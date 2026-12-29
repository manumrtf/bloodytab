#!/bin/bash
# assemble.sh A: turns A.svg into BloodyTab.icns, with every macOS size.
set -e
cd "$(dirname "$0")"; t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; mkdir "$t/i.iconset"
echo "<style>body{margin:0}img{display:block;width:1024px}</style><img src='file://$PWD/$1.svg'>" > "$t/p.html"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --mute-audio --user-data-dir="$t/c" --allow-file-access-from-files --default-background-color=00000000 --window-size=1024,1024 --screenshot="$t/g.png" "file://$t/p.html" 2>/dev/null
for n in 16 32 128 256 512; do
  sips -z $n $n "$t/g.png" --out "$t/i.iconset/icon_${n}x$n.png" >/dev/null
  sips -z $((n*2)) $((n*2)) "$t/g.png" --out "$t/i.iconset/icon_${n}x$n@2x.png" >/dev/null
done
iconutil -c icns "$t/i.iconset" -o BloodyTab.icns
