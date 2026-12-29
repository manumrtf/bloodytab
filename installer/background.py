#!/usr/bin/env python3
"""Draws the background of the installer window. Usage: python3 background.py"""
import os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "../icon"))
from draw import pour, tab
W, H = 600, 400
# Finder writes the icon names in black or in white depending on the Mac: this red is readable with both.
page = f'''<style>body{{margin:0}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="#d01a2d"/>
<path d="{pour(-40, W + 40, 34, [(52, 26, 92), (112, 18, 62), (214, 22, 74), (386, 20, 66), (486, 18, 60), (548, 28, 104)], -20)}" fill="#1c1216"/>
<path d="{tab(300, 205, 104, 16)}" fill="none" stroke="#fff6ef" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>
<text x="300" y="346" text-anchor="middle" fill="#fff6ef" font-family="system-ui" font-size="19" font-weight="700">Drag BloodyTab into Applications</text></svg>'''
with tempfile.TemporaryDirectory() as t:
    open(f"{t}/p.html", "w").write(page)
    for scale in (1, 2):
        subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--mute-audio", f"--user-data-dir={t}/c{scale}",
            f"--window-size={W},{H}", f"--force-device-scale-factor={scale}", f"--screenshot={t}/{scale}.png", f"file://{t}/p.html"], check=True, stderr=subprocess.DEVNULL)
    subprocess.run(["tiffutil", "-cathidpicheck", f"{t}/1.png", f"{t}/2.png", "-out", f"{here}/background.tiff"], check=True)
