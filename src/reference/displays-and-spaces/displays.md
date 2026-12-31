# Displays

## GetDisplaySystemState

{{routine GetDisplaySystemState}}

> **Our server:** answered. One display in one mode, with the session's size, refresh rate and scale, or empty when the seed matches. The seed starts at 8 and goes up when the display configuration changes, which no session does yet. The display's identity (id, vendor, model, UUID, color space) and the fields nobody understands have the values of the reference VM's screen.

### Display state

What `GetDisplaySystemState` returns: every display and its modes, field by field, little-endian and without alignment. The code is [`display_state`](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol_displays/display_state/index.html), and what our server puts in it is chosen in the [server's module of the same name](https://sugarplumproject.github.io/rust/linux/sugarplum_windowserver_base/skylight/displays/display_state/index.html). Offsets and types are [binary]: CoreDisplay writes them and SkyLight reads them. Read this way, the recorded 2534 bytes end exactly at the last field.

| Offset | Type | Meaning | Recorded |
| --- | --- | --- | --- |
| 0x00 | u32 | unknown | 0 |
| 0x04 | u64 | seed of the state, which the client sends back | 8 |
| 0x0c | u32 | display-changed seed (`SLSDisplayChangedSeed`) | 4 |
| 0x10 | u32 | display-mapping-changed seed (`SLSDisplayMappingChangedSeed`) | 1 |
| 0x14 | u32 | a boolean, unknown | 0 |
| 0x18 | u32 | unknown | 0 |
| 0x1c | u32 | where the configuration comes from: 0 unset, 1 hardware default, 2 saved preferences, 3 unknown, 4 app request | 1 |
| 0x20 | u32 | number of displays | 5 |

The reference VM has one real display and four offline 1×1 ones, with ids 0x3f003d to 0x3f0040.

**Display**, from its own start:

| Offset | Type | Meaning | Recorded |
| --- | --- | --- | --- |
| 0x00 | u32 | not 0: a 16-byte link description follows the display | 0 |
| 0x04 | u32 | display id | 0x5b81c5c0 |
| 0x08 | u32 × 2 | mirror parent, hardware mirror master | 0, 0 |
| 0x10 | u32 | unit number | |
| 0x14 | u32 | OpenGL mask, `1 << unit` | |
| 0x18 | u32 | unit again. If it differs from 0x10, the client takes the id XOR 0x7fffffff | |
| 0x1c | u32 × 2 | unknown | 0, 0 (0x33 on the spares) |
| 0x24 | u32 | rotation | 0 |
| 0x28 | u32 | id of the display's color space: the one whose [CopyColorSpace](color.md#copycolorspace) reply is an ICC profile [inferred] | 0x7ba06ee3 (0 on the spares) |
| 0x2c | u32 | unknown | 1 |
| 0x30 | u32 × 3 | vendor, model, serial number | 0x756e6b6e, 0x717, 0 |
| 0x3c | 16 bytes | UUID | all 0xff |
| 0x4c | 4 f64 | bounds in points | 0, 0, 1280, 800 |
| 0x6c | 4 f64 | bounds to use instead while flag 0xc0 is set | the same |
| 0x8c | 4 f64 | unknown rectangle | the same |
| 0xac | 2 f64 | a size, unknown | 0, 0 |
| 0xbc | 20 × u8 | flags, below | |
| 0xd0 | u32 × 2 | unknown | 0, 0 |
| 0xd8 | u32 | number of modes, which follow from 0xdc | 9 |
| end | i32 | index of the current mode | 8 |

Flags, one byte each: 0xbc OpenGL acceleration, 0xbd asleep, 0xbf built in, 0xc0 use the second bounds, 0xc1 does not dim, 0xc3 always in a mirror set, 0xc7 in a hardware mirror set, 0xc8 in a mirror set, 0xc9 main, 0xca online, 0xcd stereo. A display is active if it is online and awake, 0xc2 is 1 and 0xc5 is 0. The others are unknown; 0xbe, 0xc6 and 0xcc are 1 on the recorded display.

**Mode**, from its own start:

| Offset | Type | Meaning | Recorded, current mode |
| --- | --- | --- | --- |
| 0x00 | u32 | not 0: a count and that many 16-byte links follow the mode | 0 |
| 0x04 | u32 × 2 | mode number, IOKit mode id (the number plus 1) | |
| 0x0c | u32 × 2 | IOKit mode flags (`kDisplayMode…Flag`), twice; how the two differ is unknown | 0x2000409, 0x200040b |
| 0x14 | f32 | refresh rate | |
| 0x18 | u32 × 2 | size in **pixels** | 1280, 800 |
| 0x20 | u32 × 2 | size in **points** | 1280, 800 |
| 0x28 | u32 | bytes in a row, 4 per pixel | 5120 |
| 0x2c | u32 × 2 | DPI, horizontal and vertical | 72, 72 |
| 0x34 | f32 | pixels per point | 1 |
| 0x38 | string | pixel encoding, ends with a 0 byte | `--------RRRRRRRRGGGGGGGGBBBBBBBB` |
| then | u32 × 4 | depth, bits per pixel, bits per sample, samples per pixel | 4, 32, 8, 3 |
| then | u8 | not 0: not a valid mode | 0 |

The recording has no 2× mode. On macOS 27.2 the same description of a 2× mode has twice the pixels and DPI of the 1× mode with the same points, and 2 pixels per point. [mac]

## DisplayChangedSeedCheckValidity

{{routine DisplayChangedSeedCheckValidity}}

> **Our server:** answered. Compares with the server's own seed, which clients get in the [display state](#display-state). It starts at 4 and goes up when the display configuration changes, which no session does yet.

## DisplayGetRefreshTiming

{{routine DisplayGetRefreshTiming}}

> **Our server:** recorded. The interval of 1/30 s, and no last refresh. [#113](https://github.com/SugarplumProject/sugarplum/issues/113).

## CopyManagedDisplayForWindow

{{routine CopyManagedDisplayForWindow}}

> **Our server:** recorded. All 0xff. [#118](https://github.com/SugarplumProject/sugarplum/issues/118).

## ServerMightHaveAcceleration

{{routine ServerMightHaveAcceleration}}

> **Our server:** answered. The constant 0.

## GetDisplayShmem

{{routine GetDisplayShmem}}

> **Our server:** provisional. Three zeroed pages. [#108](https://github.com/SugarplumProject/sugarplum/issues/108).

## GetRealtimeDisplayInfoShmem

{{routine GetRealtimeDisplayInfoShmem}}

> **Our server:** provisional. A zeroed page. [#108](https://github.com/SugarplumProject/sugarplum/issues/108).

## GetRealtimeDisplayDataShmemPort

{{routine GetRealtimeDisplayDataShmemPort}}

> **Our server:** provisional. A valid page with the same timing as [DisplayGetRefreshTiming](#displaygetrefreshtiming), so SkyLight asks only once. The headrooms are 0. [#108](https://github.com/SugarplumProject/sugarplum/issues/108).

## AcceleratorForDisplayNumber

{{routine AcceleratorForDisplayNumber}}

> **Our server:** provisional. A null port and the request's unit, for any display.

## ServiceForDisplayNumber

{{routine ServiceForDisplayNumber}}

> **Apps:** ControlCenter asks. [mac]

> **Our server:** answered. A null port: there is no IOKit service. An unknown display gets 1007 and an unknown unit 1001, as Big Sur does for [AcceleratorForDisplayNumber](#acceleratorfordisplaynumber).

## DisplayGetPresetCount

{{routine DisplayGetPresetCount}}

> **Our server:** answered. The constant 0. An unknown display gets 1001; what Big Sur says to it is unknown.

## DisplayIsThermallyLimited

{{routine DisplayIsThermallyLimited}}

> **Our server:** answered. The constant 0. An unknown display gets 1001; what Big Sur says to it is unknown.

## CopyDisplayInfoDictionary

{{routine CopyDisplayInfoDictionary}}

> **Our server:** answered. Only the keys named first, with the values of the [display state](#display-state). An unknown display gets 1001; what Big Sur says to it is unknown.

## InitialEnableOfDisplayUpdates

{{routine InitialEnableOfDisplayUpdates}}

> **Apps:** Dock sends it each time it starts. [mac]

> **Our server:** answered. Status 0 and no effect: it shows windows from the start.
