# qmk
QMK userspace for Keebio Iris rev2, keymap `rj1` (ported from QMK Configurator export, plus tri-layer).
Layers: 0 base, 1 lower (`MO(1)`), 2 raise (`MO(2)`), 3 adjust (hold lower+raise: RGB, bootloader, EEPROM clear).
Build: `./build.sh` (compiles and regenerates `layout.html`, prints a link to it).
Flash: `./flash-left.sh` / `./flash-right.sh` (compile + flash that half; needs avrdude).
`reference-0x4c4a/` is a clone of the fork the keyboard came from (ignored by git).

Layout viewer: `python3 tools/layout_viz.py` writes `layout.html` (git-ignored) from the keymap; open it in a browser. Tabs per layer, and a key tester: click the page and press keys to see them light up.
