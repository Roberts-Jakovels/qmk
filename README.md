# qmk
QMK userspace for Keebio Iris rev2, keymap `rj1` (ported from QMK Configurator export, plus tri-layer).
Layers: 0 base, 1 lower (`MO(1)`), 2 raise (`MO(2)`), 3 adjust (hold lower+raise: RGB, bootloader, EEPROM clear).
Build: `qmk config user.overlay_dir=$PWD && qmk compile -kb keebio/iris/rev2 -km rj1`
Flash: `./flash-left.sh` / `./flash-right.sh` (compile + flash that half; needs avrdude).
`reference-0x4c4a/` is a clone of the fork the keyboard came from (ignored by git).
