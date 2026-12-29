# BloodyTab

A lightweight window switcher for Mac. It replaces ⌘Tab with a panel that shows a thumbnail of every window. Written entirely in [Blood](https://blood-lang.org/), with no C or Objective-C in between.

[Download](https://bloodyapps.com/bloodytab/) · Apple silicon only, macOS 15 or later.

## Keys

With the panel open and ⌘ held down:

| Key | What it does |
|---|---|
| Tab, ⇧Tab, arrows | Move the selection |
| W | Close the window |
| M | Minimize or restore it |
| H | Hide its app |
| Q | Quit its app |
| Esc | Cancel |

⌥Tab, icons instead of thumbnails, three sizes and which windows to list can be changed in the settings: click its icon in the Dock to see them.

## Permissions

- **Accessibility**, to detect the shortcut and bring windows to the front.
- **Screen Recording**, for the thumbnails. It is not needed with icons only. Nothing is saved to disk or sent anywhere.

## Building

You need Xcode in `/Applications` and Blood 0.0.25 in `~/.blood`.

```sh
./build.sh          # out/BloodyTab.app
source env.sh
blood test          # the logic
./check.sh list     # against your Mac, without pressing any key
```

Without a Developer ID the app is signed only for your own Mac, and macOS may ask for the permissions again after each build.

It uses a few private macOS functions for thumbnails, spaces and focus, so a system update could break it.

## Benchmarks

`benchmarks/` holds the tools and the raw results. `compare.sh` sends real ⌘Tab key presses: don't touch the keyboard while it runs.

## License

[MIT](LICENSE)
