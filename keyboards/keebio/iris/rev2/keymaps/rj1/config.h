#pragma once

// Handedness stored in EEPROM, set by flash-left.sh / flash-right.sh
#define EE_HANDS

// New device version so Windows drops its stale cached descriptors for cb10:2256
#undef DEVICE_VER
#define DEVICE_VER 0x0201
