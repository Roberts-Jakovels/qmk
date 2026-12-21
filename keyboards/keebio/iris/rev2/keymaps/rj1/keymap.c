#include QMK_KEYBOARD_H

enum layers { _BASE, _LOWER, _RAISE, _ADJUST };

// Bisect mouse (adjust layer: hold lower + raise): each key keeps one half/quadrant of the active area
// and warps the cursor to its centre. Layout mirrors a numpad: 7 8 9 / 4 5 6 / 1 2 3.
enum custom_keycodes { BIS_UL = SAFE_RANGE, BIS_U, BIS_UR, BIS_L, BIS_RST, BIS_R, BIS_DL, BIS_D, BIS_DR, BIS_CLK, BIS_RCL };

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [_BASE] = LAYOUT(
        QK_GESC, KC_1, KC_2, KC_3, KC_4, KC_5, KC_6, KC_7, KC_8, KC_9, KC_0, KC_BSPC,
        KC_TAB, KC_Q, KC_W, KC_E, KC_R, KC_T, KC_Y, KC_U, KC_I, KC_O, KC_P, KC_CAPS,
        KC_LSFT, KC_A, KC_S, KC_D, KC_F, KC_G, KC_H, KC_J, KC_K, KC_L, KC_SCLN, KC_QUOT,
        KC_LCTL, KC_Z, KC_X, KC_C, KC_V, KC_B, KC_HOME, KC_END, KC_N, KC_M, KC_COMM, KC_DOT, KC_SLSH, KC_ENT,
        KC_LGUI, MO(1), KC_SPC, KC_SPC, MO(2), KC_RALT
    ),
    [_LOWER] = LAYOUT(
        KC_TILD, KC_EXLM, KC_AT, KC_HASH, KC_DLR, KC_PERC, KC_CIRC, KC_AMPR, KC_ASTR, KC_LPRN, KC_RPRN, KC_PGUP,
        KC_GRV, KC_TRNS, KC_UP, KC_TRNS, KC_TRNS, KC_LPRN, KC_RPRN, KC_P7, KC_P8, KC_P9, KC_P0, KC_PGDN,
        KC_TRNS, KC_LEFT, KC_DOWN, KC_RGHT, KC_VOLU, KC_LBRC, KC_RBRC, KC_P4, KC_P5, KC_P6, KC_PLUS, KC_PIPE,
        KC_MUTE, KC_MPRV, KC_MPLY, KC_MNXT, KC_VOLD, KC_LCBR, KC_NO, KC_NO, KC_RCBR, KC_P1, KC_P2, KC_P3, KC_MINS, KC_TRNS,
        KC_TRNS, KC_TRNS, KC_DEL, KC_DEL, KC_TRNS, KC_P0
    ),
    [_RAISE] = LAYOUT(
        KC_F12, KC_F1, KC_F2, KC_F3, KC_F4, KC_F5, KC_F6, KC_F7, KC_F8, KC_F9, KC_F10, KC_F11,
        RM_TOGG, KC_EXLM, KC_UP, KC_HASH, KC_DLR, KC_PERC, KC_CIRC, KC_AMPR, KC_ASTR, KC_LPRN, KC_RPRN, QK_BOOT,
        RM_NEXT, KC_LEFT, KC_DOWN, KC_RGHT, KC_PGUP, KC_UNDS, KC_EQL, KC_HOME, RM_HUEU, RM_SATU, RM_VALU, KC_BSLS,
        KC_MUTE, KC_MSTP, KC_MPLY, KC_VOLD, KC_PGDN, KC_MINS, KC_LPRN, KC_TRNS, KC_PLUS, KC_END, RM_HUED, RM_SATD, RM_VALD, EE_CLR,
        KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS
    ),
    [_ADJUST] = LAYOUT(
        KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS,
        RM_TOGG, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, KC_TRNS, BIS_UL, BIS_U, BIS_UR, KC_TRNS, QK_BOOT,
        RM_NEXT, RM_HUEU, RM_SATU, RM_VALU, KC_TRNS, KC_TRNS, KC_TRNS, BIS_L, BIS_RST, BIS_R, KC_TRNS, KC_TRNS,
        KC_TRNS, RM_HUED, RM_SATD, RM_VALD, KC_TRNS, KC_TRNS, KC_PGUP, KC_PGDN, KC_TRNS, BIS_DL, BIS_D, BIS_DR, KC_TRNS, EE_CLR,
        KC_TRNS, KC_TRNS, BIS_CLK, BIS_RCL, KC_TRNS, KC_TRNS
    )
};

static void bis_reset(void);

// Hold MO(1) + MO(2) together -> ADJUST
layer_state_t layer_state_set_user(layer_state_t state) {
    if (!layer_state_cmp(update_tri_layer_state(state, _LOWER, _RAISE, _ADJUST), _ADJUST)) bis_reset();
    return update_tri_layer_state(state, _LOWER, _RAISE, _ADJUST);
}

static float x0 = 0, y0 = 0, x1 = 1, y1 = 1;

static void bis_reset(void) { x0 = y0 = 0; x1 = y1 = 1; }

// h: -1 keep left, +1 keep right; v: -1 keep top, +1 keep bottom (0 = no change on that axis)
static void bis_step(int h, int v) {
    float mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
    if (h < 0) x1 = mx; else if (h > 0) x0 = mx;
    if (v < 0) y1 = my; else if (v > 0) y0 = my;
    digitizer_in_range_on();
    digitizer_set_position((x0 + x1) / 2, (y0 + y1) / 2);
}

bool process_record_user(uint16_t keycode, keyrecord_t *record) {
    if (!record->event.pressed) return true;
    switch (keycode) {
        case BIS_UL:  bis_step(-1, -1); return false;
        case BIS_U:   bis_step(0, -1);  return false;
        case BIS_UR:  bis_step(1, -1);  return false;
        case BIS_L:   bis_step(-1, 0);  return false;
        case BIS_R:   bis_step(1, 0);   return false;
        case BIS_DL:  bis_step(-1, 1);  return false;
        case BIS_D:   bis_step(0, 1);   return false;
        case BIS_DR:  bis_step(1, 1);   return false;
        case BIS_RST: bis_reset(); bis_step(0, 0); return false; // clear: back to full screen, cursor to centre
        case BIS_CLK:
            tap_code16(MS_BTN1); // same path as right click; digitizer tip was not seen as a click on Linux
            bis_reset();
            return false;
        case BIS_RCL:
            tap_code16(MS_BTN2); // mouse button acts where the digitizer left the cursor
            bis_reset();
            return false;
    }
    return true;
}
